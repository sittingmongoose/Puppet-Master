# Planning Wizard

> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: "Puppet Master" only. This document is compiled from bootstrap ledger `pldg-20260618-001-prd-planning-wizard`; the ledger remains source-lineage memory, while this live Plan doc is canonical after compilation.

> **PlanProfile:** New Plan Authoring Profile

## 0. Scope

Planning Wizard is the finished-product planning workspace that consumes an Approved PRD Pack, normalized requirements input, or structured Assistant Chat seed and turns it into implementation-ready Plans, a Final Plan Pack, and an ApprovedPlanPack suitable for Plan Compile after explicit `Approve And Build` approval.


## 1. Ownership And Consumers

Planning Wizard owns PlanningRun, topic graph, topic agents, topic-scoped ledger work, Planning Context Capsules, topic conversion and audits, final integration, Planning Amendments, compile readiness, ApprovedPlanPack authority, Planning Wizard GUI states, `wizard_status` and the wizard `attention_required` / `blocked` lifecycle (PWIZ-038), and the Approve And Build transition. It consumes PRD Builder, Assistant Chat, Goal Runtime, Plan Document System, Plan To Node Compilation, Automated Testing, Executor, Contracts, source-control, permissions, Final GUI, Orchestrator, and HITL contracts without owning low-level runtime execution after Executor activation.

Planning Wizard may self-initiate web/search/fetch/extract/research/deep-research/crawl/map (`websearch`, `webfetch`, `webextract`, `webresearch`, `webcrawl`, `webmap`) and Site Reader/browser evidence through the shared PM WebOperation/BrowserAction dispatcher when current external facts, docs, issues, PRs, URLs, visual/dynamic pages, project context, comparative research, or source authority materially changes planning. The resulting read receipts, extract receipts, citations, browser artifacts, source-selection reasons, research closure states, and failure states are planning evidence only until explicit approval; they may flow into Planning Context Capsules, topic ledgers, topic plans, audit findings, Final Plan Pack source refs, and ApprovedPlanPack lineage, but they do not create WorkNodes, NodeSeeds, executable queues, runtime code, implementation files, production build tasks, or Plan Compile authority by themselves. Retired Chain Wizard wording remains compatibility/search lineage only and does not become a dependency or product term.


## 2. Canonical PlanUnits


### PWIZ-001 - Planning Wizard Naming, Inputs, And Handoff Seeds


```yaml
plan_unit_id: PWIZ-001
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'The canonical product name is Planning Wizard; Chain Wizard and Plan Wizard are stale names that must be retired from active product prose, UI, commands, events, and contracts. Planning Wizard accepts exactly three canonical input seed families before topic work begins: ApprovedPRDPack, normalized_requirements_pack, or assistant_chat_handoff_seed. Each seed preserves source identity, version, hashes, warnings, amendments, lineage, project context, and bounded work_intent axes; multiple compatible intents such as feature work plus release PR delivery may overlap in one PlanningRun without collapsing project context into a single lossy mode enum. Send to Planning Wizard creates a structured seed containing goal, scope, project, requirements, assumptions, open questions, source message references, artifacts, repository context, and suggested mode rather than copying an unbounded transcript. Its requirement_refs name each requirement once; an empty list says that nobody counted them (PWIZ-028). When Assistant Chat already contains sufficient planning-intake intent, the handoff may construct a traceable seed or draft PRD Pack and begin Planning Wizard intake without forcing the user through repeated PRD Builder questions.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- Canonical input seeds preserve identity, version/hash, warnings, lineage, project context, and multiple compatible work_intent axes.
- "A chat asks for a contact form, a mailing list and an imprint: the seed's requirement_refs has three entries. Wrong: the seed says only that it contains requirements, and nobody can count them."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: owner_drift
reasoning_tier: standard
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/FinalGUISpec.md
- Plans/00-plans-index.md
- Plans/Contracts_V0.md
- Plans/assistant-chat-design.md
- Plans/PRD_Builder.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0002
- pldg-20260618-001-prd-planning-wizard:atom-0039
- pldg-20260618-001-prd-planning-wizard:atom-0040
- pldg-20260618-001-prd-planning-wizard:atom-0041
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/01-naming-and-boundaries.md#SRC-NAMING
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/03-planning-wizard.md#SRC-PLANNING
source_atom_ids:
- atom-0002
- atom-0039
- atom-0040
- atom-0041
decision_refs:
- dec-0001
correction_refs:
- corr-0002
preserved_exact_tokens:
- Planning Wizard
- Chain Wizard
- Plan Wizard
- Approved PRD Pack
- ApprovedPRDPack
- normalized_requirements_pack
- Assistant Chat handoff seed
- assistant_chat_handoff_seed
- Send to Planning Wizard
- structured seed
- fast-path
negative_constraints:
- Do not use Chain Wizard or Plan Wizard as current terminology.
- Do not use the raw Assistant Chat transcript as the sole Planning Wizard handoff.
- Do not sacrifice provenance, quality warnings, or readiness validation to avoid repetition.
- Do not collapse overlapping compatible work intents or project context into a single lossy mode enum.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/FinalGUISpec.md
- Plans/00-plans-index.md
- Plans/Contracts_V0.md
- Plans/assistant-chat-design.md
- Plans/PRD_Builder.md
```

## GUI approval and Plan Compile launch repair addendum (2026-07-02)

This addendum closes the Approve And Build defects from the PMConcept readiness report. It does not create WorkNodes, NodeSeeds, executable queues, implementation files, runtime dispatch, generated governance artifacts, or a governance seal.

The production final-review control dispatches `cmd.planning_wizard.approve_and_build`. The command payload carries the exact final-review CAS/currentness values shown to the user: `project_id`, `planning_run_id`, PlanningRun revision, topic map version, `approved_plan_pack_id`, pack version/hash, project-context snapshot hash, PlanUnit index hash, acceptance-unit index hash, testing policy hash, final audit/closure hash, approval actor, and deterministic idempotency key.

Approval fails closed when any planning state, source pack, project context, topic readiness, audit closure, testing policy, Plan index input, or displayed final-review CAS input changed after the user reviewed it. A stale failure routes to bounded revalidation or final-review refresh; it must not silently approve a different plan.

Successful approval atomically writes `approval_cas_receipt`, publishes `PlanApproved`, creates or binds exactly one `PlanCompileRun`, and returns the durable `plan_compile_run_id` synchronously. Projection reconciliation may show a pending launch shell in Orchestrator Plan Compile, but run identity itself may not be left to eventual projection. Duplicate delivery with the same CAS inputs and idempotency key returns the same `PlanCompileRun`.

Planning Wizard and PlanApproved records consume `execution_unit_context` only through the Executor-owned contract in `Plans/Executor_Protocol.md` and `Plans/execution_unit_context.schema.json`. They must not define a local context field list, must not persist an embedded context payload without `schema_version`, and must not store secrets, tokens, passwords, credentials, API keys, provider auth values, or local machine secrets in the context payload.

Persisted Planning Wizard approval, PlanApproved, and final-review events consume the canonical EventRecord envelope in `Plans/Contracts_V0.md#EventRecord` and `Plans/event_record.schema.json`. Planning Wizard owns approval behavior and CAS/idempotency semantics, but it must not copy the EventRecord field set or treat the EventRecord schema as permission to emit PlanCompile runtime artifacts.

The Planning Wizard and PMConcept concept surface must not expose `START`, `BUILD`, `Start Chain`, or `Approve & Continue` as ordinary build-launch controls. `Approve And Build` is the only ordinary final planning approval-to-PlanCompileRun launch authority; later controls are post-approval Plan Compile or runtime controls with scoped commands, disabled reasons, receipt effects, and stale-projection behavior.


### PWIZ-002 - PlanningRun Aggregate, Thread Topology, Context, And Intent Axes


```yaml
plan_unit_id: PWIZ-002
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Each planning topic, integration pass, and attached audit/repair activity is a bounded child thread grouped by planning_run_id and thread_group_id under one collapsible Planning Run parent. PlanningRun owns source pack identity, project and work-intent context, thread group, global planning ledger, dynamic topic map, topic threads, topic plan drafts, amendments, invalidations, audit cycles, final plan pack, status, hashes, and handoff events. Planning Wizard classifies project context independently from work intent so overlapping cases such as an existing Git repository plus feature work plus PR delivery are represented without a misleading single mode enum. Project context supports greenfield, existing local project, existing Git repository, remote SSH project, and fork or external upstream contexts, with explicit repository and host facts. Work intent supports new product, feature or enhancement, refactor or rewrite,
  bugfix or bounded task, and contribution PR, and may include more than one compatible delivery intent.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "A planning topic, integration pass and attached audit or repair activity each appear as a bounded child thread grouped under one collapsible Planning Run parent by planning_run_id and thread_group_id."
- "An existing Git repository plus feature work plus PR delivery is recorded as one PlanningRun with more than one compatible delivery intent, not as a single mode enum."
- "The PlanningRun record owns the source pack identity, thread group, topic map, topic plan drafts, amendments, invalidations, audit cycles, final plan pack, status and hashes."
- "The whole wizard is not one unbounded transcript: topic, integration and audit work sit in separate bounded child threads."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: owner_drift
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/assistant-chat-design.md
- Plans/FinalGUISpec.md
- Plans/Contracts_V0.md
- Plans/storage-plan.md
- Plans/FileSafe.md
- Plans/GitHub_Integration.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0009
- pldg-20260618-001-prd-planning-wizard:atom-0042
- pldg-20260618-001-prd-planning-wizard:atom-0043
- pldg-20260618-001-prd-planning-wizard:atom-0044
- pldg-20260618-001-prd-planning-wizard:atom-0045
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/08-gui-threads-and-navigation.md#SRC-GUI
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/03-planning-wizard.md#SRC-PLANNING
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/04-project-context-and-source-control.md#SRC-PROJECT
source_atom_ids:
- atom-0009
- atom-0042
- atom-0043
- atom-0044
- atom-0045
decision_refs:
- dec-0003
- dec-0010
correction_refs:
- corr-0005
preserved_exact_tokens:
- planning_run_id
- thread_group_id
- collapsible
- PlanningRun
- topic map
- project context
- work intent
- greenfield
- existing local project
- existing Git repository
- remote SSH
- fork or external upstream
- new product
- feature or enhancement
- refactor or rewrite
- bugfix
- contribution PR
negative_constraints:
- Do not use one unbounded transcript for the entire Planning Wizard.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/assistant-chat-design.md
- Plans/FinalGUISpec.md
- Plans/Contracts_V0.md
- Plans/storage-plan.md
- Plans/FileSafe.md
- Plans/GitHub_Integration.md
```


### PWIZ-003 - Dynamic Topic Graph And Topic Operations


```yaml
plan_unit_id: PWIZ-003
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Planning Wizard derives an initial topic graph from the input pack, project/repository context, work intent, risk, and known defaults rather than enforcing a fixed list of sections. Possible topics include overview, product behavior, GUI or UX, backend, data, integrations, security, permissions, testing, deployment, migration, observability, and risks, but actual titles and scope are evidence-driven. The controller can add, split, merge, rename, defer, reopen, reorder, and mark topics impacted, recording the reason, source refs, dependencies, user-visible origin, and resulting invalidations. The GUI suggests a next topic and conversational sequence while the underlying topic map preserves dependencies and allows safe navigation, reopening, and parallel background work. Topic dependency gating derives a locked presentation for topics whose dependency topics are not yet resolved: a not_started topic with unmet depends_on topics is blocked from open and conversion, shows a visible gating affordance naming its unmet dependencies (Unlocks after the named dependency topics are Ready), remains view-only while locked, and unlocks in cascade as its dependencies become Ready.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "A not_started topic whose depends_on topics are unmet is blocked from open and conversion, stays view-only, and shows a gating affordance naming its unmet dependencies."
- "A gated topic unlocks in cascade as its dependencies become Ready."
- "The initial topic graph is derived from the input pack, project and repository context, work intent, risk and known defaults rather than a fixed list of sections."
- "An add, split, merge, rename, defer, reopen, reorder or mark-impacted operation records its reason, source refs, dependencies, user-visible origin and resulting invalidations."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: owner_drift
reasoning_tier: standard
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/FinalGUISpec.md
- Plans/Contracts_V0.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0046
- pldg-20260618-001-prd-planning-wizard:atom-0047
- pldg-20260618-001-prd-planning-wizard:atom-0048
- pldg-20260618-001-prd-planning-wizard:atom-0049
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/03-planning-wizard.md#SRC-PLANNING
source_atom_ids:
- atom-0046
- atom-0047
- atom-0048
- atom-0049
decision_refs:
- dec-0010
correction_refs: []
preserved_exact_tokens:
- dynamic topic map
- topic graph
- GUI / UX
- Security
- Testing
- add_topic
- split_topic
- merge_topics
- mark_topic_impacted
- suggested order
- dependency graph
negative_constraints:
- Do not hardcode one universal topic taxonomy for all projects.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/FinalGUISpec.md
- Plans/Contracts_V0.md
```


### PWIZ-004 - Topic Agents, Context Capsules, Questions, And Safe Autonomy


```yaml
plan_unit_id: PWIZ-004
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Every substantive Planning Wizard exchange must append an event and update topic-scoped planning atoms plus any affected global decisions, constraints, dependencies, invalidations, amendments, questions, and handoff state before the turn is complete. Each topic agent receives a bounded Planning Context Capsule containing approved PRD summary, project context, global decisions and constraints, glossary, relevant prior topic-plan summaries, dependencies, assumptions, questions, and artifact references. Each topic conversation is handled by a fresh topic agent with a bounded thread, topic brief, Context Capsule, relevant sources, and topic-scoped write card. A small plan takes the one pass of PWIZ-028 instead. Each topic agent asks gap-driven questions relevant to its active topic and implementation-readiness risks, using known answers and defaults so it does not drift into unrelated domains. Planning Wizard proactively resolves behavior, state, data, identity, permissions,
  failure modes, edge cases, integration constraints, acceptance evidence, currentness, idempotency, migration, operations, and implementation boundaries. The controller answers auto-resolvable gaps from evidence, applies safe defaults with recorded assumptions, and defers downstream-only details; it asks the user only for genuine product direction, risk acceptance, destructive authority, credentials, legal policy, or irreconcilable ambiguity, and for each risky choice (PWIZ-012).'
gui_related: false
gui_classification_reason: Backend, planning, contract, governance, or workflow behavior rather than visual presentation.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "Each topic agent receives a bounded Planning Context Capsule holding the approved PRD summary, project context, global decisions and constraints, glossary, relevant prior topic-plan summaries, dependencies, assumptions, questions and artifact references."
- "Each topic conversation runs in a fresh topic agent with a bounded thread, a topic brief, the Context Capsule, the relevant sources and a topic-scoped write card. A small plan takes the one pass of PWIZ-028 instead."
- "The controller answers an auto-resolvable gap from evidence, applies a safe default with a recorded assumption, or defers a downstream-only detail, and asks the user only for product direction, risk acceptance, destructive authority, credentials, legal policy or irreconcilable ambiguity, and for each risky choice (PWIZ-012)."
- "A topic agent's questions are gap-driven and specific to its active topic and its implementation-readiness risks, so it does not drift into unrelated domains."
- "A substantive Planning Wizard exchange is complete only once its event append and the update of its topic-scoped planning atoms, with any affected global decisions, constraints, dependencies, invalidations, amendments, questions and handoff state, have been written."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: owner_drift
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/Planning_Ledger_System.md
- Plans/assistant-chat-design.md
- Plans/Goal_Runtime_System.md
- Plans/human-in-the-loop.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0011
- pldg-20260618-001-prd-planning-wizard:atom-0016
- pldg-20260618-001-prd-planning-wizard:atom-0050
- pldg-20260618-001-prd-planning-wizard:atom-0051
- pldg-20260618-001-prd-planning-wizard:atom-0052
- pldg-20260618-001-prd-planning-wizard:atom-0053
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/03-planning-wizard.md#SRC-PLANNING
source_atom_ids:
- atom-0011
- atom-0016
- atom-0050
- atom-0051
- atom-0052
- atom-0053
decision_refs:
- dec-0004
- dec-0011
correction_refs:
- corr-0004
- corr-0006
preserved_exact_tokens:
- after every substantive turn
- topic_id
- global planning state
- Planning Context Capsule
- fresh topic agent
- bounded thread
- topic-relevant
- gap-driven
- behavior
- state
- failure modes
- idempotency
- safe defaults
- minimal HITL
negative_constraints:
- Do not advance a topic from chat state that has not been durably synchronized.
- Do not inject all prior raw chat histories and complete raw ledgers into every topic agent by default.
- Do not ask generic questions that do not materially affect the active topic.
- Do not convert ordinary planning uncertainty into a Needs user decision blocker.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/Planning_Ledger_System.md
- Plans/assistant-chat-design.md
- Plans/Goal_Runtime_System.md
- Plans/human-in-the-loop.md
```


### PWIZ-005 - Topic Ledger, Invalidation, Amendments, And PRD Immutability


```yaml
plan_unit_id: PWIZ-005
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Topic agents write topic_id-scoped records into one Planning Run ledger plus global records for cross-topic decisions and constraints, avoiding independent ledgers that can silently disagree. A later decision that changes a prior topic''s assumptions or outputs marks affected topic drafts stale_due_to_dependency_change, stale_due_to_new_scope, or requires_recompile/requires_reaudit and propagates impact through typed topic dependencies. New information during planning becomes a planning clarification, immutable Planning Amendment, out_of_current_approved_scope item, or PRD revision request according to materiality and impact. Approved PRD Packs remain immutable; Planning Wizard records amendments or requests a successor PRD rather than editing the approved source snapshot in place.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "Topic agents write topic_id-scoped records into one Planning Run ledger plus global records, rather than each topic keeping a disconnected authoritative ledger."
- "A later decision that changes a prior topic's assumptions marks the affected drafts stale_due_to_dependency_change, stale_due_to_new_scope or requires_recompile/requires_reaudit, and propagates the impact through typed topic dependencies."
- "A topic is not left marked Ready after a material dependency change."
- "Planning Wizard records a Planning Amendment or requests a successor PRD rather than editing the approved source snapshot in place, and the Approved PRD Pack stays immutable."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: stale_or_forbidden_behavior
reasoning_tier: standard
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/Planning_Ledger_System.md
- Plans/Contracts_V0.md
- Plans/FinalGUISpec.md
- Plans/PRD_Builder.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0054
- pldg-20260618-001-prd-planning-wizard:atom-0055
- pldg-20260618-001-prd-planning-wizard:atom-0056
- pldg-20260618-001-prd-planning-wizard:atom-0057
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/03-planning-wizard.md#SRC-PLANNING
source_atom_ids:
- atom-0054
- atom-0055
- atom-0056
- atom-0057
decision_refs:
- dec-0011
- dec-0013
correction_refs: []
preserved_exact_tokens:
- topic_id
- global records
- stale_due_to_dependency_change
- requires_recompile
- requires_reaudit
- Planning Amendment
- PRD revision request
- immutable Approved PRD Pack
negative_constraints:
- Do not create disconnected authoritative ledgers per topic.
- Do not leave a topic marked Ready after a material dependency change.
- Do not silently rewrite approved PRD input from Planning Wizard.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/Planning_Ledger_System.md
- Plans/Contracts_V0.md
- Plans/FinalGUISpec.md
- Plans/PRD_Builder.md
```


### PWIZ-006 - Topic Conversion, Audit, Ready State, And Checkpoints


```yaml
plan_unit_id: PWIZ-006
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'At topic closure, a separate Overseer conversion agent transforms accepted topic ledger records into a versioned Topic Plan Draft or PlanUnit candidates with exact source lineage, assumptions, open non-blocking items, and cross-topic impacts. Per-topic conversion provides readable, audited planning outputs for subsequent agents and user progress, while a later global integration pass remains mandatory. A new Auditor agent checks ledger-to-plan fidelity, unsupported claims, exact tokens, negative constraints, acceptance, dependencies, images, and open items; a separate repair agent fixes findings and a new Auditor rechecks until pass or a typed blocker. A small plan takes the one pass of PWIZ-028 instead. A topic becomes Ready after successful conversion and audit; users may review or reopen any topic, but ordinary flow does not require a user confirmation after every topic. A risky choice (PWIZ-012), and a migration, legal/compliance or
  similarly high-risk decision, needs the user to confirm it by itself.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- 'Amended 2026-09-17 by PWIZ-028: the audit and repair loop this unit describes is bounded. A topic becomes Ready after the deterministic checks pass, one scoped review has run, one bounded repair round has addressed that review''s blocking findings with a further seal, and a re-review limited to the affected rows finds no blocking finding.'
- 'Amended 2026-09-17 by PWIZ-028: findings remaining after the affected-rows re-review are recorded as open questions on the plan with their severity and citations; they do not block Ready unless a later review raises one to blocking.'
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: stale_or_forbidden_behavior
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/Plan_Document_System.md
- Plans/Goal_Runtime_System.md
- Plans/FinalGUISpec.md
- Plans/human-in-the-loop.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Planning_Wizard.md#PWIZ-028
- Plans/Decision_Log.md#DL-066
- pldg-20260618-001-prd-planning-wizard:atom-0058
- pldg-20260618-001-prd-planning-wizard:atom-0059
- pldg-20260618-001-prd-planning-wizard:atom-0060
- pldg-20260618-001-prd-planning-wizard:atom-0061
- pldg-20260618-001-prd-planning-wizard:atom-0062
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/03-planning-wizard.md#SRC-PLANNING
source_atom_ids:
- atom-0058
- atom-0059
- atom-0060
- atom-0061
- atom-0062
decision_refs:
- dec-0012
correction_refs: []
preserved_exact_tokens:
- Topic Plan Draft
- topic closure
- Overseer
- per-topic conversion
- audit
- repair
- re-audit
- Ready
- high-risk checkpoint
negative_constraints:
- Do not require later topic agents to interpret every prior raw ledger before continuing.
- 'Amended 2026-09-17 by PWIZ-028: do not read the audit, repair and re-audit sequence in this unit as repeating until a review returns no findings.'
- 'Amended 2026-09-17 by PWIZ-028: do not hold a topic out of Ready over a finding that is recorded as an open question and is not blocking.'
owner_hints:
- Plans/Planning_Wizard.md
- Plans/Plan_Document_System.md
- Plans/Goal_Runtime_System.md
- Plans/FinalGUISpec.md
- Plans/human-in-the-loop.md
```


### PWIZ-007 - Final Integration, Plan Review, And Visual References


```yaml
plan_unit_id: PWIZ-007
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'After required topics are Ready, a fresh Overseer agent reconciles topic drafts into a coherent Final Plan Pack, resolves duplicates and owner boundaries, and computes cross-topic dependencies, consistency, and compile readiness. A small plan takes the one pass of PWIZ-028 instead. Final planning review uses the shared live document preview, selection context menu, comments, source inspection, challenge, targeted revision, and annotation status system used by PRD Builder. Plan review also provides a per-topic live Topic Plan Draft preview scoped to the selected topic, with an expand overlay and selection-driven annotate, comment, and send-back actions that reuse the PRD Builder annotation status system at topic granularity; a topic-scope send-back injects a revision request into that topic''s embedded Assistant Chat instance, runs a bounded revision micro-track, and bumps the Topic Plan Draft version, while a PRD-scope send-back always records a durable revision request note in the ledger-backed projection. Planning topics may accept uploaded reference images and generate wireframes, architecture diagrams, data-flow diagrams, state diagrams, or visual references through the existing image system, with artifact IDs, provenance, topic links, version, and status. Images are supporting references; any requirement, decision, constraint, flow, or acceptance implication introduced by an image must also be written into the planning ledger and canonical Plan text.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: [F3-146, F3-322]
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "Final plan integration runs only after the required topics reach Ready, and the Final Plan Pack is produced by a fresh Overseer agent that reconciles the topic drafts. A small plan takes the one pass of PWIZ-028 instead."
- "The integration pass resolves duplicates and owner boundaries and computes cross-topic dependencies, consistency and compile readiness before the pack is offered for review."
- "A topic-scope send-back injects a revision request into that topic's own embedded chat, runs a bounded revision micro-track, and then bumps that topic's Topic Plan Draft version."
- "A PRD-scope send-back always records a revision request note in the ledger-backed projection, so the note is still there after a reload."
- "A requirement, decision, constraint, flow or acceptance implication carried by a reference image also appears in the planning ledger and the canonical Plan text, never only inside the image."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: owner_drift
reasoning_tier: standard
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/Plan_Document_System.md
- Plans/FinalGUISpec.md
- Plans/assistant-chat-design.md
- Plans/Media_Generation_and_Capabilities.md
- Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0063
- pldg-20260618-001-prd-planning-wizard:atom-0064
- pldg-20260618-001-prd-planning-wizard:atom-0065
- pldg-20260618-001-prd-planning-wizard:atom-0066
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/03-planning-wizard.md#SRC-PLANNING
source_atom_ids:
- atom-0063
- atom-0064
- atom-0065
- atom-0066
decision_refs:
- dec-0012
correction_refs: []
preserved_exact_tokens:
- Final Plan Pack
- cross-topic integration
- live document preview
- selection context menu
- uploaded reference image
- generated reference image
- supporting reference
- text remains canonical
negative_constraints:
- Do not leave a material requirement only inside an image.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/Plan_Document_System.md
- Plans/FinalGUISpec.md
- Plans/assistant-chat-design.md
- Plans/Media_Generation_and_Capabilities.md
- Plans/Project_Output_Artifacts.md
```

Targeted revision uses `Plans/PRD_Builder.md#PRDB-014` (`Primitive:TargetedRevisionPass`).


### PWIZ-008 - Project Context, Discovery, Setup Authority, And Currentness


```yaml
plan_unit_id: PWIZ-008
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'After the user selects or provides a project, Planning Wizard may automatically inspect local or remote paths, repository presence, current branch, remotes, status, file tree, package managers, frameworks, configuration, architecture signals, and test commands without mutation. Planning intake can attach an existing local directory, Git repository, optional GitHub repository, or remote SSH host and project root, recording host, path, repository identity, currentness, and permissions. Clone, fork, repository creation, git init, remote changes, branch checkout or creation, worktree creation, commit, push, PR creation, stash, discard, reset, and protected-branch operations require the applicable permission policy and durable receipts. Planning Wizard records repository context and may perform explicitly authorized project setup, but implementation worktree allocation, mutation preparation, and execution safe points belong to Executor
  provisioning after Plan Compile. For greenfield work, Planning Wizard can create a directory, initialize Git, select an initial branch, create an empty or baseline initialization commit, and optionally connect or create a GitHub repository when explicitly authorized. For an SSH project, discovery, FileSafe, Git, worktrees, commands, testing, path authority, safe points, and execution occur on the remote host through the authorized adapter, with no silent local fallback. Contribution PR mode records upstream and fork identities, base and head branches, contribution policy, compatibility expectations, required checks, commit policy, and optional PR delivery without conflating those with implementation truth. The Approved Plan Pack carries a hash-addressed project-context snapshot containing repository identity, host, path, branch, remotes, dirty state, codebase scan facts, test-capability facts, and currentness conditions.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "After the user selects or provides a project, Planning Wizard may automatically inspect local or remote paths, repository presence, current branch, remotes, status, file tree, package managers, frameworks, configuration, architecture signals and test commands, and such an inspection mutates nothing."
- "A clone, fork, repository creation, git init, remote change, branch checkout or creation, worktree creation, commit, push, PR creation, stash, discard, reset or protected-branch operation requires the applicable permission policy and a durable receipt."
- "With an SSH project, discovery, FileSafe, Git, worktrees, commands, testing, path authority, safe points and execution all take place on the remote host through the authorized adapter."
- "An Approved Plan Pack carries a hash-addressed project-context snapshot with repository identity, host, path, branch, remotes, dirty state, codebase scan facts, test-capability facts and currentness conditions."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: owner_drift
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/FileSafe.md
- Plans/WorktreeGitImprovement.md
- Plans/GitHub_Integration.md
- Plans/Permissions_System.md
- Plans/Executor_Protocol.md
- Plans/Contracts_V0.md
- Plans/Plan_To_Node_Compilation.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0067
- pldg-20260618-001-prd-planning-wizard:atom-0068
- pldg-20260618-001-prd-planning-wizard:atom-0070
- pldg-20260618-001-prd-planning-wizard:atom-0071
- pldg-20260618-001-prd-planning-wizard:atom-0072
- pldg-20260618-001-prd-planning-wizard:atom-0075
- pldg-20260618-001-prd-planning-wizard:atom-0076
- pldg-20260618-001-prd-planning-wizard:atom-0077
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/04-project-context-and-source-control.md#SRC-PROJECT
source_atom_ids:
- atom-0067
- atom-0068
- atom-0070
- atom-0071
- atom-0072
- atom-0075
- atom-0076
- atom-0077
decision_refs:
- dec-0014
- dec-0015
correction_refs: []
preserved_exact_tokens:
- read-only project discovery
- git status
- current branch
- local path
- Git repository
- GitHub
- SSH
- authority
- receipt
- git init
- push
- PR creation
- Executor provisioning
- implementation worktree
- greenfield
- baseline initialization commit
- remote host
- no silent local fallback
- upstream
- fork
- base branch
- head branch
- PR
- project-context snapshot
- currentness
negative_constraints:
- Do not create implementation worktrees or execution safe points as an implicit Planning Wizard side effect.
- Do not run against an unrelated local copy when remote context is active.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/FileSafe.md
- Plans/WorktreeGitImprovement.md
- Plans/GitHub_Integration.md
- Plans/Permissions_System.md
- Plans/Executor_Protocol.md
- Plans/Contracts_V0.md
- Plans/Plan_To_Node_Compilation.md
```


### PWIZ-009 - Testing Topic Boundary


```yaml
plan_unit_id: PWIZ-009
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'The Planning Wizard Testing topic covers existing commands, frameworks, required environments, credentials or services, evidence expectations, exclusions, risk areas, accessibility, performance, security, and manual validation needs, then passes them to the automated testing system. It finds them as PWIZ-115 says and asks the user only what PWIZ-115 leaves to the user.'
gui_related: false
gui_classification_reason: Backend, planning, contract, governance, or workflow behavior rather than visual presentation.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "In a project that has a test command and a test framework, the topic's record names both and the file each was found in, and the user is asked nothing about them."
- "In a project whose checks need an account only the user has, the topic asks for it in one plain question, and without an answer it records a typed blocker."
- "A part the user excludes from testing, and a check the user wants to make by hand, reach the automated testing system in the user's own words."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: owner_drift
reasoning_tier: standard
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/Automated_Testing_System.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0099
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/05-testing-and-visible-verification.md#SRC-TESTING
source_atom_ids:
- atom-0099
decision_refs: []
correction_refs: []
preserved_exact_tokens:
- Testing topic
- evidence expectations
negative_constraints:
- Do not let topic chat replace Test Capability Discovery or the automated test planner.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/Automated_Testing_System.md
```


### PWIZ-010 - Approve And Build And ApprovedPlanPack Authority


```yaml
plan_unit_id: PWIZ-010
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'The Planning Wizard final approval button and command label is exactly Approve And Build. Approve And Build creates a versioned immutable ApprovedPlanPack containing canonical Plan docs, PlanUnit and acceptance-unit snapshots and hashes, source PRD Pack, project-context snapshot, amendments, policies, testing requirements, audit evidence, closure records, open findings, a context record for every typed decision card that was not asked, or its reason and its source where it is recorded as already settled (Plans/Plan_To_Node_Compilation.md#PNC-041), and the pending record of every asked soft card not yet answered (PWIZ-133), readiness report, and planning-ledger lineage references. It also holds the approved_plan_index of Plans/plans_to_code_handoff.schema.json, which a program makes from these parts and from which every WorkNodeRequest is filled and proved complete (Plans/Plan_To_Node_Compilation.md#PNC-042). The ApprovedPlanPack and frozen canonical PlanUnit and acceptance-unit indexes are Plan Compile authority; the Planning Wizard ledger remains source and reasoning lineage rather than executable canon. In the finished-product native runtime contract, ordinary Approve And Build flow immediately creates or resumes exactly one PlanCompileRun and proceeds without a second Start Build confirmation; optional HITL checkpoints are policy exceptions, not the default. Planning Wizard consumes execution_unit_context only through the Executor-owned Plans/Executor_Protocol.md and Plans/execution_unit_context.schema.json contract. During the current bootstrap ledger-to-Plans lane, this remains a product contract and does not launch PlanCompile. After Approve And Build succeeds locally, the application automatically switches to the Orchestrator
  page and opens the Plan Compile tab so the user sees launch reconciliation and compilation starting.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: [PWIZ-133]
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- Planning Wizard references the Executor-owned execution_unit_context schema instead of redefining context fields.
- The ApprovedPlanPack carries every typed decision card that was not asked, unless it is recorded as already settled, as a context record (PWIZ-133), never as a disposition, an applied change, an open finding or an unresolved item, and WorkNode creation reads it under Plans/Plan_To_Node_Compilation.md#PNC-041.
- Approve And Build applies PWIZ-133's rule for typed decision cards still pending and never approves, applies or hides one.
- An ApprovedPlanPack whose approved_plan_index leaves out the questions, the journeys or the build rules of a PlanUnit is refused before a WorkNodeRequest is filled from it, and the same pack with them passes.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: owner_drift
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/FinalGUISpec.md
- Plans/UI_Command_Catalog.md
- Plans/Contracts_V0.md
- Plans/Project_Output_Artifacts.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Executor_Protocol.md
- Plans/execution_unit_context.schema.json
- Plans/Planning_Ledger_System.md
- Plans/Goal_Runtime_System.md
- Plans/Orchestrator_Page.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0101
- pldg-20260618-001-prd-planning-wizard:atom-0102
- pldg-20260618-001-prd-planning-wizard:atom-0103
- pldg-20260618-001-prd-planning-wizard:atom-0106
- pldg-20260618-001-prd-planning-wizard:atom-0107
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/06-approve-build-plan-compile-worknodes.md#SRC-COMPILE
source_atom_ids:
- atom-0101
- atom-0102
- atom-0103
- atom-0106
- atom-0107
decision_refs:
- dec-0020
- dec-0021
correction_refs:
- corr-0011
- corr-0012
preserved_exact_tokens:
- Approve And Build
- ApprovedPlanPack
- immutable
- PlanUnit index
- acceptance-unit index
- lineage
- automatic_after_approval
- PlanCompileRun
- execution_unit_context
- schema_version
- Orchestrator
- Plan Compile tab
negative_constraints:
- Do not treat mutable planning-ledger projections as the sole Plan Compile authority.
- Do not require a redundant ordinary Start Build confirmation after Approve And Build.
- Do not redefine execution_unit_context required fields, optional fields, enum values, or nullability in Planning Wizard or PlanApproved payloads.
- Do not persist execution_unit_context payloads without schema_version or with secrets, tokens, passwords, credentials, API keys, provider auth values, or local machine secrets.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/FinalGUISpec.md
- Plans/UI_Command_Catalog.md
- Plans/Contracts_V0.md
- Plans/Project_Output_Artifacts.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Executor_Protocol.md
- Plans/execution_unit_context.schema.json
- Plans/Planning_Ledger_System.md
- Plans/Goal_Runtime_System.md
- Plans/Orchestrator_Page.md
```


### PWIZ-014 - Approve And Build CAS, Currentness, And Approval Transaction Boundary


```yaml
plan_unit_id: PWIZ-014
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Approve And Build is a compare-and-swap approval transaction over the exact PlanningRun revision, topic map version, ApprovedPlanPack identity, pack version, pack hash, project-context snapshot hash, PlanUnit index hash, acceptance-unit index hash, testing policy hash, and final audit/closure hash that were displayed in the final review. The approval command must carry those currentness inputs and fail closed when any planning state, source pack, project context, topic readiness, audit closure, testing policy, or Plan index input changes between final review and approval. A successful transaction atomically writes approval_cas_receipt, PlanApproved, and PlanCompileRun_created_or_bound, and returns the PlanCompileRun identity synchronously; projection reconciliation may lag, but run identity may not. PlanApproved and approval receipts consume any execution_unit_context payload through the Executor-owned schema and must preserve schema_version when embedding that packet. Duplicate delivery with the same CAS inputs and idempotency key returns the same PlanCompileRun. A stale CAS input routes to bounded revalidation or final-review refresh rather than silently approving a different plan.'
gui_related: true
gui_classification_reason: Approve And Build is a user-visible approval command and launch transition, while the CAS/currentness boundary is runtime contract behavior.
depends_on: [PWIZ-010, PWIZ-012, SP-231]
unblocks: []
acceptance_criteria:
- The final review shows the exact pack, PlanningRun revision, topic map version, project-context hash, PlanUnit and acceptance-unit index hashes, testing policy hash, and final audit/closure hash used by approval.
- Approve And Build fails closed when any displayed approval input changes before the approval commit.
- Approval writes an approval CAS receipt and synchronously creates or binds exactly one PlanCompileRun identity.
- "`cmd.planning_wizard.approve_and_build` exposes projected availability, disabled reason, UICommandResponse, approval receipt, and canonical PlanApproved/PlanCompileRun-created-or-bound effects without emitting fabricated command_applied events."
- Embedded execution_unit_context payloads, if present, carry schema_version and follow the Executor-owned schema.
- Duplicate approval delivery with the same idempotency key and CAS inputs returns the existing PlanCompileRun.
- The storage rows whose owner_doc names this unit are materialized here in the form SP-231 sets, and each of these rows passes SP-231's checks for a single row.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-plans-verify.py validate-prd-planning-runtime-contracts
risk_class: stale_approval_build_race
reasoning_tier: high
context_scope: approve_and_build_cas_boundary
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/UI_Command_Catalog.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Executor_Protocol.md
- Plans/execution_unit_context.schema.json
- Plans/Goal_Runtime_System.md
- Plans/prd_planning_runtime_contracts.json
- Plans/prd_planning_runtime_contracts.schema.json
node_compile_hint:
  mode: approve_and_build_cas_currentness
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- external_report:PRD_Planning_Runtime_Second_Sweep/approve_and_build_cas_gap
preserved_exact_tokens:
- Approve And Build
- compare-and-swap
- PlanningRun revision
- topic map version
- ApprovedPlanPack
- pack_hash
- project-context snapshot
- PlanUnit index hash
- acceptance-unit index hash
- PlanCompileRun
- execution_unit_context
- schema_version
negative_constraints:
- Do not approve mutable planning state that changed after final review.
- Do not leave PlanCompileRun identity to eventual projection reconciliation.
- Do not convert stale approval inputs into a successful build launch.
- Do not redefine execution_unit_context required fields, optional fields, enum values, or nullability in approval payloads.
- Do not persist execution_unit_context payloads without schema_version or with secrets, tokens, passwords, credentials, API keys, provider auth values, or local machine secrets.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/UI_Command_Catalog.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Executor_Protocol.md
- Plans/execution_unit_context.schema.json
- Plans/Goal_Runtime_System.md
```


### PWIZ-011 - Product-Native Planning Audit And Repair Ownership


```yaml
plan_unit_id: PWIZ-011
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Planning Wizard workflow and Auditor own AuditCycle, AuditFinding, RepairAttempt, AuditClosure, and CertificationReceipt records rather than Goal Runtime (DL-472, DL-478). Every Topic Plan Draft receives a scoped fidelity audit/repair loop, and the integrated Final Plan Pack receives a separate broad multi-specialist audit/repair loop before user review and approval. A small plan takes the one pass of PWIZ-028 instead. Final Plan Pack audit covers PRD and ledger fidelity, exact details, unsupported inventions, owner and consumer placement, cross-topic conflicts, implementation readiness, testing readiness, security/data/permissions consistency, repository currentness, source lineage, schemas, mechanics, and future compile readiness. The final audit controller must launch multiple bounded read-only specialist agents in parallel for distinct defect families, persist assignments and results, reduce findings, run bounded repairs, and re-audit until all
  findings are durably closed or a true typed blocker remains. Audit findings have stable finding keys, source and artifact hashes, closure status, evidence, reason, repair attempts, and reopen conditions so unchanged closed findings become previously closed rather than recurring forever. Audit and repair subagents inspect, classify, compare, and propose; the Planning Run controller or assigned canonical artifact owner performs serialized writes, updates closures, and issues certification.'
gui_related: false
gui_classification_reason: Backend, planning, contract, governance, or workflow behavior rather than visual presentation.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- 'Amended 2026-09-17 by PWIZ-028: the audit and repair loop this unit owns is bounded. A sealed plan is accepted when the deterministic checks pass, one scoped review has run, one bounded repair round has addressed that review''s blocking findings with a further seal, and a re-review limited to the affected rows finds no blocking finding.'
- 'Amended 2026-09-17 by PWIZ-028: a finding still standing after the affected-rows re-review is durably closed by being recorded as an open question on the plan with its severity and citations, and a later review may raise it to blocking.'
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: implementation_readiness
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/Goal_Runtime_System.md
- Plans/Contracts_V0.md
- Plans/Plan_Document_System.md
- Plans/Plan_To_Node_Compilation.md
- Plans/storage-plan.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Planning_Wizard.md#PWIZ-028
- Plans/Decision_Log.md#DL-066
- pldg-20260618-001-prd-planning-wizard:atom-0130
- pldg-20260618-001-prd-planning-wizard:atom-0131
- pldg-20260618-001-prd-planning-wizard:atom-0132
- pldg-20260618-001-prd-planning-wizard:atom-0133
- pldg-20260618-001-prd-planning-wizard:atom-0134
- pldg-20260618-001-prd-planning-wizard:atom-0135
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/07-audit-readiness-and-safety.md#SRC-AUDIT
source_atom_ids:
- atom-0130
- atom-0131
- atom-0132
- atom-0133
- atom-0134
- atom-0135
decision_refs:
- dec-0026
- dec-0012
correction_refs:
- corr-0009
- corr-0008
preserved_exact_tokens:
- AuditCycle
- AuditFinding
- RepairAttempt
- AuditClosure
- CertificationReceipt
- topic audit
- final audit
- semantic fidelity
- implementation readiness
- source lineage
- multiple bounded read-only specialist agents in parallel
- durably closed
- finding_key
- previously_closed
- reopen conditions
- sole writer
- serialized writes
negative_constraints:
- Do not make superseded experimental pipeline artifacts part of the product audit architecture.
- Do not certify a broad final audit performed by one agent when parallel specialist review is required.
- Do not allow parallel repair subagents to race canonical Plan writes.
- 'Amended 2026-09-17 by PWIZ-028: do not read "re-audit until all findings are durably closed" as repairing and re-reviewing until a review returns no findings.'
- 'Amended 2026-09-17 by PWIZ-028: do not treat a finding recorded as a non-blocking open question as an unclosed finding that withholds acceptance.'
owner_hints:
- Plans/Planning_Wizard.md
- Plans/Goal_Runtime_System.md
- Plans/Contracts_V0.md
- Plans/Plan_Document_System.md
- Plans/Plan_To_Node_Compilation.md
- Plans/storage-plan.md
```


### PWIZ-012 - Compile Readiness, Traceability, Blockers, And User Decisions


```yaml
plan_unit_id: PWIZ-012
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Before Approve And Build, active first-party Plans and the ApprovedPlanPack contain zero unresolved stubs, TODOs, TBDs, FIXMEs used as deferred work, placeholders, empty required sections, fake acceptance criteria, mock production behavior, or deferred implementation details. A context-aware incomplete-content validator runs at Planning Wizard approval, Plan Compile certification, and WorkNode completion (Goal completion carries no check, DL-478) across active Plans, compile artifacts, first-party code, tests, generated outputs, and delivery artifacts. Historical quotations, compatibility notes, vendor or third-party sources, generated lockfiles, and rules that mention TODO or stub terminology are not false positives, while empty functions, panic or unimplemented paths, placeholder returns, fake tests, and implement-later prose are blockers. The only permitted incomplete item is a user_approved_incomplete_item naming the exact artifact and span, reason,
  risk, approver, downstream disposition, expiration or reopen condition, and evidence; broad permission to leave TODOs is invalid. A requirement whose acceptance criteria the user deferred to WorkNode creation is such an item only as PWIZ-112 states, and a WorkNodeRequest drafted from it stays blocked until its criteria are written and checked (Plans/Plan_To_Node_Compilation.md#PNC-039). Planning is compile-ready only when all required topics are Ready or explicitly excluded, ledgers are synchronized, topic plans compiled and audited, invalidations resolved, final integration and final audit completed, testing requirements captured, project context current, source lineage complete, zero-incomplete gate passed, and immutable ApprovedPlanPack can be created. Implementation readiness requires behavior, actors and identity, data and state transitions, edge and failure cases, permissions, currentness and idempotency, UI commands and states where applicable, adapters and side effects, validation surfaces, acceptance evidence, dependencies, and handoff contracts. Every material plan and compile claim must trace to an Approved PRD Pack, user planning answer, accepted Planning Amendment, repository fact, reference artifact,
  explicit system policy, or recorded assumption; unsupported invented claims are audit defects. Classify gaps as auto_resolvable, safe_default_with_assumption, defer_to_plan_compile, defer_to_worknode_system, requires_user_policy_decision, requires_user_risk_acceptance, requires_external_credential, or true infrastructure/runtime blocker. Only product policy with no safe inference, material risk acceptance, destructive or irreversible operations, credentials or permissions, legal/compliance authority, irreconcilable user preference conflicts, or a risky choice may block for user decision. A risky choice is one that touches personal data, security, money or deletion, or that cannot be undone. It is put to the user as a question of its own and needs the user''s answer to that very question. A yes to the PRD, to the plan or to another question never counts for it. A card that puts such a choice is a hard card (PWIZ-133), whoever makes it, also when its options differ only in what somebody pays or in whose data they use. So it is always asked, unless the user already answered that same choice and the card names that answer as its source. No limit on the number of questions holds it back. It has its answer before Approve And Build. The plan lists each such choice with the words of its answer, and the Auditor of PWIZ-006 looks for one that was not named. Money here is what a person pays, is charged or gets back; how many tokens or how much quota a run uses is no money while it costs nothing extra.'
gui_related: false
gui_classification_reason: Backend, planning, contract, governance, or workflow behavior rather than visual presentation.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "Before Approve And Build, the active first-party Plans and the ApprovedPlanPack hold no unresolved stub, placeholder, empty required section, fake acceptance criterion, mock production behaviour or deferred implementation detail, apart from a user_approved_incomplete_item."
- "The only permitted incomplete item is a user_approved_incomplete_item naming the exact artifact and span, the reason, the risk, the approver, the downstream disposition, the expiration or reopen condition and the evidence."
- "A broad permission to leave incomplete items in place is not valid."
- "Only product policy with no safe inference, material risk acceptance, a destructive or irreversible operation, credentials or permissions, legal or compliance authority, an irreconcilable user preference conflict, or a risky choice may block for a user decision."
- "A choice that touches personal data, security, money or deletion, or that cannot be undone, has its own question and its own answer before Approve And Build. A yes to the whole plan does not stand in for it. A program sees a listed choice without its answer; only the Auditor can find a choice nobody named."
- "A card about money or about personal data is never left unasked and never still pending at Approve And Build, also when no option is less safe than another. Wrong: the plan takes the payment service that costs 3 percent, and the user learns of it from the first bill."
- "The user wrote 'delete an account after two years without a visit'. The plan lists that choice with these words and does not ask again. Wrong: 'looks good', said about the whole plan, is listed as the answer to it."
- "All questions that the chosen depth allows are asked, and how long bookings are kept is still open: that question comes as well. Wrong: the plan keeps them for ever, because no question was left."
- "A user-approved deferral of placeholder-only acceptance criteria is valid only for a named non-risky requirement under PWIZ-112. A WorkNodeRequest drafted from that unit stays blocked until its real criteria are written and checked."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: stale_or_forbidden_behavior
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/Plan_Document_System.md
- Plans/Progression_Gates.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Executor_Protocol.md
- Plans/Automated_Testing_System.md
- Plans/Contracts_V0.md
- Plans/human-in-the-loop.md
- Plans/Goal_Runtime_System.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card plan-rules (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--plan-rules.json), rule 2: risky choices get a question of their own, and a yes to the whole plan never counts for them.'
- pldg-20260618-001-prd-planning-wizard:atom-0136
- pldg-20260618-001-prd-planning-wizard:atom-0137
- pldg-20260618-001-prd-planning-wizard:atom-0138
- pldg-20260618-001-prd-planning-wizard:atom-0139
- pldg-20260618-001-prd-planning-wizard:atom-0140
- pldg-20260618-001-prd-planning-wizard:atom-0141
- pldg-20260618-001-prd-planning-wizard:atom-0142
- pldg-20260618-001-prd-planning-wizard:atom-0143
- pldg-20260618-001-prd-planning-wizard:atom-0144
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/07-audit-readiness-and-safety.md#SRC-AUDIT
source_atom_ids:
- atom-0136
- atom-0137
- atom-0138
- atom-0139
- atom-0140
- atom-0141
- atom-0142
- atom-0143
- atom-0144
decision_refs:
- dec-0027
- dec-0028
correction_refs:
- corr-0010
preserved_exact_tokens:
- zero
- stubs
- TODOs
- TBDs
- placeholders
- Planning Wizard approval
- Plan Compile certification
- WorkNode completion
- context-aware
- user_approved_incomplete_item
- compile-ready
- behavior
- state transitions
- failure cases
- idempotency
- acceptance evidence
- traceability
- unsupported claim
- auto_resolvable
- safe_default_with_assumption
- requires_user_risk_acceptance
- exceptional user decision
negative_constraints:
- No stubs or TODOs at all unless the user explicitly approves the exact item.
- Do not accept a broad 'allow TODOs' exception.
- Do not certify invented planning details with no source or explicit assumption.
- Do not block on ordinary details that safe defaults, evidence, or downstream stages can resolve.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/Plan_Document_System.md
- Plans/Progression_Gates.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Executor_Protocol.md
- Plans/Automated_Testing_System.md
- Plans/Contracts_V0.md
- Plans/human-in-the-loop.md
- Plans/Goal_Runtime_System.md
```


### PWIZ-013 - Planning Run GUI, Topic Progress, And Attached Audits


```yaml
plan_unit_id: PWIZ-013
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Planning Wizard GUI shows a collapsible parent named for the plan or project with child topic threads, dynamically added topics, final integration, final review, and attached audit/repair activity. The user remains in one Planning Wizard workspace with topic map, active Assistant Chat panel, live plan preview, source/annotation/readiness panels, the decision cards panel (PWIZ-133), and bounded backend child threads loaded as selected. Topic cards represent not_started, active, ledger_syncing, ledger_synced, compiling, auditing, repairing, ready, impacted, reopened, deferred, and blocked, with clear dependency and origin badges. Long-running topic conversion, audit, repair, final integration, and final audit display active stage, progress counts, assignment counts, findings fixed, current pass, and user-relevant status so the interface never appears stalled. Audit and repair children are attached under their topic or final Plan Pack and summarized in activity/progress
  views; detailed agent traces and evidence may be expanded without cluttering the default thread tree. The workspace additionally hosts per-topic plan preview and annotation panels and an embedded Assistant Chat instance slot per topic conversation as defined by PWIZ-019, while the separate Assistant Chat side panel remains available.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: [PWIZ-133]
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "A topic card in the Planning Run tree shows its state from not_started, active, ledger_syncing, ledger_synced, compiling, auditing, repairing, ready, impacted, reopened, deferred and blocked, and carries a dependency badge and an origin badge."
- "Long-running topic conversion, audit, repair, final integration and final audit show the active stage, progress counts, assignment counts, findings fixed, the current pass and user-relevant status, so the interface never appears stalled."
- "Audit and repair children are attached under their topic or the final Plan Pack and summarized in the activity and progress views, while detailed agent traces expand without cluttering the default thread tree."
- "A backend subagent or audit thread is not presented as its own separate top-level app surface."
- "The workspace hosts the decision cards panel tab of PWIZ-133 beside its other panels, outside the chat transcript."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: owner_drift
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/FinalGUISpec.md
- Plans/assistant-chat-design.md
- Plans/Orchestrator_Page.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0147
- pldg-20260618-001-prd-planning-wizard:atom-0148
- pldg-20260618-001-prd-planning-wizard:atom-0149
- pldg-20260618-001-prd-planning-wizard:atom-0150
- pldg-20260618-001-prd-planning-wizard:atom-0151
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/08-gui-threads-and-navigation.md#SRC-GUI
source_atom_ids:
- atom-0147
- atom-0148
- atom-0149
- atom-0150
- atom-0151
decision_refs: []
correction_refs:
- corr-0005
- corr-0006
preserved_exact_tokens:
- collapsible
- Planning Run
- child topic
- one Planning Wizard page
- active chat panel
- ledger_syncing
- compiling
- auditing
- repairing
- impacted
- progress counts
- audit pass
- attached audit child
- collapsed
negative_constraints:
- Do not present every backend subagent or audit thread as a separate top-level app surface.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/FinalGUISpec.md
- Plans/assistant-chat-design.md
- Plans/Orchestrator_Page.md
```



## Assistant redesign: BSD, Wonderer and Grill Me in the Planning Wizard start flow (2026-09-03)

### Additive Correction v4 — Grill Me is +25 here too (QMAX-020)

`PM_Assistant_v2_Additive_Correction_v4` sets the Grill Me extension to **25**,
retiring the former `+10`. It applies to the Planning Wizard's own owner-defined
question scope; the Assistant's per-strategy bases (Plan 3/6/8, Deep Plan
10/15/20) belong to `Plans/Assistant_Plan_Runtime.md` and none of them becomes
this workflow's base. One counter still serves the whole run, and the global
duplicate-prevention registry still suppresses a question already answered in
an imported thread or planning context.


`Plans/Collaborative_Workflows.md` §9.4 fixes the shared-registry boundary for
Wonderer and Grill Me and states that their **placement** is owned here. This
section is that placement. It is canonical live specification text for this owner
document.

### The three start-flow options

The Planning Wizard start flow offers exactly three additive options. Each is off unless
the user selects it, none of them is required to start, and none changes what
Planning Wizard produces:

| Option | What it adds | When it runs |
|---|---|---|
| **Back Seat Driver** | A separate passive advisor over the run, at the stages bound in Settings. | Continuously, under `Plans/Back_Seat_Driver.md` §4 and §13. |
| **Wonderer** | A built-in Persona plus a reusable methodology Skill that explores adjacent domains and overlooked possibilities. | **Early**, while the shape of the problem is still open. |
| **Grill Me** | A reusable methodology Skill applied through a dedicated participant role that widens the question frontier. | **Near the end** of discovery and topic work, once enough is known to ask sharp questions. |

### Ordering is a rule, not a default

Wonderer runs early and Grill Me runs late **because the two do opposite jobs**.
Wonderer widens the space of things that might matter, which is only useful before
the shape is fixed. Grill Me closes the remaining decisions, which is only possible
once there is something specific to decide. Running Grill Me first produces
confident questions about the wrong subject; running Wonderer last produces leads
nobody has time to research. The flow therefore fixes the order rather than
offering it as a preference.

### Questions

A **shared global question history** spans the whole run. A question already
answered in this run's earlier topics is not asked again, and semantic duplicates
are merged rather than re-asked in new words. Answers are captured in the active
PRD or Wizard state through this owner; Grill Me itself stores nothing.

Grill Me raises the run's effective question allowance by the configured extension
(default **+25**), and the allowance is **shared across participants** — it is a
budget for the run, not a per-agent quota. Grill Me routes answerable factual
questions to research rather than to the user: finding facts is the workflow's job
and deciding is the user's.

The **+25** applies to the Planning Wizard's own owner-defined question scope
(its per-topic question counters). It does not import the
Assistant's per-strategy bases: BrainStorm's 20, Deep Thorough's 10, and the
regular Plan's 3/6/8 are Assistant Plan strategy values owned by
`Plans/Assistant_Plan_Runtime.md` (`QMAX-001..004`, `QMAX-020`) and none of them
becomes this workflow's base. One counter still serves the whole run: a question
first presented here is charged once and is not re-charged on revision, restart,
retry, or reopen, and the global duplicate-prevention registry still suppresses a
question already answered in an imported thread or planning context.

### Authority

None of the three can implement, execute or approve anything.

- Wonderer's leads remain **hypotheses until researched**, and are labelled that way
  wherever they appear. A lead is never promoted to a finding by assertion.
- Grill Me has no implementation authority: it cannot mutate the target project,
  cannot start execution, and cannot approve anything.
- Back Seat Driver is read-only and never gates a stage. Planning Wizard completes
  identically whether BSD is Off, Auto, On, degraded or quarantined.
- Wonderer and Grill Me do **not** participate in hidden PlanUnit, WorkNode, audit,
  execution or certification stages unless explicitly invoked as ordinary agents for
  a relevant visible planning task. Back Seat Driver may cover those stages under
  `Plans/Back_Seat_Driver.md` §13.

Persona identity and storage remain owned by `Plans/Personas.md`; Skill identity,
discovery and bounded materialization remain owned by `Plans/Skills_System.md`;
participant-role semantics remain owned by `Plans/Collaborative_Workflows.md` §9.
This section owns only where the three options appear in this flow and when they run.

ContractRef: ContractName:Plans/Collaborative_Workflows.md, ContractName:Plans/Back_Seat_Driver.md, ContractName:Plans/Personas.md, ContractName:Plans/Skills_System.md

## 3. Contracts, Schemas, Events, Or Data Shapes

The core data shapes are PlanningRun, thread_group_id, topic map, topic_id-scoped ledger records, Planning Context Capsule, Topic Plan Draft, Planning Amendment, Final Plan Pack, ApprovedPlanPack, PlanApproved event, project-context snapshot, blocker taxonomy, audit records, readiness states, and source-lineage refs.


## 4. Integration Surfaces

Planning Wizard integrates with PRD Builder through Approved PRD Pack, with Assistant Chat through structured handoff seeds and bounded child threads, with Goal Runtime through conversion/audit/specialist roles, with Plan Compile through ApprovedPlanPack and PlanApproved, and with Orchestrator through immediate Plan Compile navigation after approval.


## 5. Validation And Acceptance

Acceptance requires synchronized ledgers, ready or explicitly excluded topics, audited topic plans, resolved invalidations, final integration, final audit, source lineage, captured testing requirements, current project context, zero unapproved incomplete content, a durable ApprovedPlanPack, and a passing approval CAS/currentness check before Plan Compile authority exists.


## 6. Plan-To-Node Readiness

Planning Wizard can approve a pack for Plan Compile but does not itself create runtime WorkNodes, NodeSeeds, executable queues, implementation files, final node manifests, or production build tasks. End-to-end pipeline implementation readiness remains unproven until the clean-room fixture suite passes.

The final-review Approve And Build control consumes `Plans/.implementation_readiness/buildability_gate_report.json` as a product gate. Captured source, plan-complete documentation, green validators, and semantic closure are preconditions only; they do not enable Approve And Build unless `buildability_gate_passed=true`. While blocked, the disabled reason lists every open blocker family and its exact owner docs, and `PNC-019` surfaces as a hard disabled reason.


## 7. Deferred, Retired, Compatibility, And Non-Goals

Retired current-product terms `Chain Wizard`, `Plan Wizard`, and `Start Chain` are compatibility/search lineage only. Legacy chain-wizard docs are migrated/redirected consumers, not current owners for the finished Planning Wizard workflow.


## 8. Source Lineage And Governance

Compiled from `Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/`. The ledger remains source-lineage memory; generated shard and evidence coverage, Spec Lock hashes, and plan-graph references include this owner doc after the bounded audit repair and governance seal. `Plans/auto_decisions.jsonl` remains deterministic-log managed and is not product prose authority.

## Ledger Compile Addendum - pldg-20260622-001-fff

### PWIZ-015 - Planning Wizard Source Picker Discovery Consumer

```yaml
plan_unit_id: PWIZ-015
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Planning Wizard source/context pickers use DiscoveryService to find relevant project files for planning context without creating WorkNodes. Requests use planning_wizard_source_picker, planning_context intent, project/worktree or remote/SSH identity, policy_context, and file or content_candidate target kinds. Selected candidates preserve ranked provenance in Planning Context Capsules and expose stale, fallback, denied, hidden-by-policy, and no-results states in the picker. Selected sources are planning evidence only; later implementation still performs exact content verification before edits.
gui_related: true
gui_classification_reason: This is the Planning Wizard source/context picker GUI behavior.
depends_on: [F3-399, T-161, SP-217, F2-191]
unblocks: [ATS-011]
acceptance_criteria:
  - Planning Wizard source/context pickers route through DiscoveryService.
  - Selected candidate provenance is preserved in Planning Context Capsules.
  - Discovery selection does not create WorkNodes, NodeSeeds, executable queues, or implementation work.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future Planning Wizard source pick local/SSH tests.
  - Future policy-hidden source no-leak tests.
risk_class: planning_source_context_drift
reasoning_tier: standard
context_scope: planning_wizard_source_picker
implementation_surfaces: [Plans/Planning_Wizard.md, future Planning Wizard source picker]
node_compile_hint: {mode: planning_wizard_discovery_consumer, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260622-001-fff:atom-0027
  - pldg-20260622-001-fff:atom-0038
  - pldg-20260622-001-fff:atom-0044
  - pldg-20260622-001-fff:atom-0045
  - pldg-20260622-001-fff:atom-0059
  - pldg-20260622-001-fff:atom-0087
  - pldg-20260622-001-fff:atom-0088
  - pldg-20260622-001-fff:atom-0090
  - pldg-20260622-001-fff:state/consumer_conformance_matrix.json#planning_wizard_source_picker
source_atom_ids: [atom-0027, atom-0038, atom-0044, atom-0045, atom-0059, atom-0087, atom-0088, atom-0090]
preserved_exact_tokens: ["Planning Wizard", "planning_wizard_source_picker", "Planning Context Capsules", "planning_context", "content_candidate", "Chain Wizard", "no WorkNodes"]
negative_constraints:
  - Do not revive Chain Wizard terminology.
  - Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks from source selection.
  - Do not copy unbounded transcripts or unrelated source context.
owner_hints: [Plans/Planning_Wizard.md, Plans/FinalGUISpec.md, Plans/Tools.md, Plans/storage-plan.md]
```


## Ledger Compile Addendum - pldg-20260626-001-feature-name

This addendum compiles accepted source-lineage obligations from bootstrap ledger `pldg-20260626-001-feature-name` into this existing owner/consumer doc. It creates canonical PlanUnits only; it does not create WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, generated governance artifacts, or production build tasks.

### PWIZ-016 - Planning Wizard Historical Plan Pack Records

```yaml
plan_unit_id: PWIZ-016
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: Planning Wizard Plan artifacts, Final Plan Packs, ApprovedPlanPacks, and related exports must write
  immutable project-scoped history records that Orchestrator History can browse, compare, export, reopen, and send
  forward subject to currentness and authority checks. Final/approved plan outputs are retained forever by default;
  retained drafts, intermediate outputs, previous versions, archive state, package identity, source-lineage metadata,
  source ledger atom lineage where applicable, and manifest identity remain available for deep compare and filtered
  history.
gui_related: false
gui_classification_reason: Defines Planning Wizard output/history record obligations; GUI presentation is owned
  by Orchestrator History.
depends_on:
- SP-219
unblocks:
- OP-026
- POA-051
acceptance_criteria:
- Live PlanUnit exists in the adjudicated owner doc with reciprocal ledger source_lineage.
- Exact source tokens, negative constraints, owner hints, and user corrections are preserved in PlanUnit metadata.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks
  are created by this compile.
- "A Planning Wizard Plan artifact, Final Plan Pack, ApprovedPlanPack or related export writes an immutable, project-scoped history record that Orchestrator History can browse."
- "Orchestrator History can compare, export, reopen and send forward those records only subject to currentness and authority checks."
- "A final or approved plan output is retained forever by default."
- "Retained drafts, intermediate outputs, previous versions, archive state, package identity, source-lineage metadata, ledger atom lineage where applicable and manifest identity stay available for deep compare and filtered history."
validation_surfaces:
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260626-001-feature-name
- python3 scripts/pm-plan-index.py validate
- git diff --check
risk_class: planning_history_lineage_loss
reasoning_tier: standard
context_scope: planning_wizard_history_records
implementation_surfaces:
- Plans/Planning_Wizard.md
- future Planning Wizard output records
node_compile_hint:
  mode: planning_history_record_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260626-001-feature-name:atom-0008
- pldg-20260626-001-feature-name:atom-0015
- pldg-20260626-001-feature-name:atom-0016
- pldg-20260626-001-feature-name:atom-0024
- pldg-20260626-001-feature-name:atom-0025
- pldg-20260626-001-feature-name:atom-0034
- pldg-20260626-001-feature-name:atom-0035
- pldg-20260626-001-feature-name:atom-0047
- pldg-20260626-001-feature-name:atom-0052
- pldg-20260626-001-feature-name:atom-0066
- chat:misc-history-scope
- Plans/PRD_Builder.md
- Plans/Planning_Wizard.md
- Plans/Project_Output_Artifacts.md
- Plans/Runtime_Artifacts_Panel.md
- chat:history-defaults-answers
- chat:history-scope-retention-actions-answers
- chat:history-columns-toggle-deep-compare-answers
- chat:history-source-index-answer
- chat:history-projection-lifecycle-answer
- chat:history-pressure-test-request
- chat:history-pressure-test-defaults-answer
source_atom_ids:
- atom-0008
- atom-0015
- atom-0016
- atom-0024
- atom-0025
- atom-0034
- atom-0035
- atom-0047
- atom-0052
- atom-0066
decision_refs:
- dec-0002
- dec-0003
- dec-0004
- dec-0005
- dec-0008
- dec-0009
- dec-0011
- dec-0012
preserved_exact_tokens:
- see historical documents that are made
- by documents I mean the plans and PRD docs that are created by the wizard
- plans and PRD docs
- created by the wizard
- By default it should show only final/approved outputs
- final/approved outputs
- it can be exapnded by the user to show everything
- show everything
- retained forever by default
- 'yes'
- retention/archive rules
- deeper is mvp
- Compare versions
- rendered document diff
- package/source-lineage metadata
- ledger-atom diff
- immutable historical records
- project-scoped unified History index/projection
- source-of-truth shape
- wizard save/approval
- run lifecycle
- artifact/evidence write
- archive/unarchive
- lineage/manifest events
- Before compile
- pressure-test
- remaining underspecified History surfaces
negative_constraints:
- Do not collapse PRD Builder outputs, Planning Wizard outputs, Plan packs, and runtime artifacts into an anonymous
  flat document list.
- Do not treat mutable draft projections as the same thing as immutable approved packs or historical snapshots.
- Do not show every draft/intermediate artifact in the default Documents view.
- Do not hide final/approved artifacts inside raw ledger or export-only views.
- Do not make expanded history indistinguishable from approved/final history.
- Do not omit authority labels such as draft, approved, final, superseded, exported, or generated when showing everything.
- Do not apply ordinary draft/intermediate retention cleanup to final/approved outputs by default.
- Do not silently remove final/approved outputs from History.
- Do not promise draft/intermediate rows remain visible forever by default.
- Do not make archived/hidden all-history rows indistinguishable from deleted records.
- Do not ship compare versions as rendered-text-only in MVP.
- Do not hide source-lineage or package identity changes when comparing historical wizard documents.
- Do not compare by path or title alone when canonical document/package IDs exist.
- Do not let comparison mutate or merge historical records.
- Do not implement the History surface as fragile cross-subsystem ad hoc scans at view time.
- Do not make the History read model global or cross-project by default.
- Do not rely on view-time scanning as the primary way to discover normal History changes.
- Do not omit archive/unarchive or lineage/manifest updates from the projection lifecycle.
- Do not treat this pressure-test as permission to write canonical Plans.
- Do not create Plans/.plan_index, WorkNodes, NodeSeeds, executable queues, Spec_Lock, shards, evidence, plan_graph,
  or auto_decisions.
- Do not compile without a future explicit compile request.
owner_hints:
- Plans/PRD_Builder.md
- Plans/Planning_Wizard.md
- Plans/Project_Output_Artifacts.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/storage-plan.md
- Plans/Contracts_V0.md
- Plans/Orchestrator_Page.md
- Plans/FinalGUISpec.md
- Plans/UI_Command_Catalog.md
- Plans/Permissions_System.md
```

## Ledger Compile Addendum - pldg-20260701-001-feature-intake

This addendum compiles first-run onboarding handoff behavior from bootstrap ledger `pldg-20260701-001-feature-intake` into Planning Wizard ownership. It does not create WorkNodes, NodeSeeds, executable queues, implementation files, runtime dispatch, generated governance artifacts, or a governance seal.

### PWIZ-017 - Superseded Provider-First Handoff Source Lineage

```yaml
plan_unit_id: PWIZ-017
unit_type: source_lineage_disposition
status: retired
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  PWIZ-017 preserves the 2026-07-01 four-screen, provider-first, direct-to-Planning-Wizard proposal as historical
  source lineage only. It is not current Product Onboarding choreography, command authority, or landing-page authority.
  PWIZ-021 through PWIZ-023 own the current eleven-stage `welcome` / `simple_path` / `first_project` /
  `source_control_setup` / `server_storage_client` / `remote_access_setup` / `review_setup_plan` /
  `automatic_preparation` / `provider_setup` / `free_models_setup` / `ready` flow, its six-stage connect-existing shortcut, durable migration, and optional
  three-chapter Guided Tour.
  Provider and advanced setup are optional and deferrable, incomplete provider state remains a truthful warning rather
  than a false Health/Doctor Ready claim; PWIZ-023's September 3 correction makes Planning Wizard the tour destination.
  The current handoff
  consumes bounded typed Onboarding state and owner receipt refs rather than a raw transcript or legacy
  `onboarding_setup_state` shape. The retired exact copy and tokens below remain searchable for migration and audit;
  they do not authorize a provider gate, a `cmd.onboarding.*` command family, or replay of owner work.
gui_related: true
gui_classification_reason: Preserves the retired visible first-run choreography and copy solely for audit and migration lineage.
depends_on: [PWIZ-021, PWIZ-022, PWIZ-023]
unblocks: []
acceptance_criteria:
  - The four-screen/provider-first order, mandatory provider prompt, legacy setup-state shape, and direct landing behavior are classified as source-lineage rather than current product authority.
  - Current behavior routes through PWIZ-021 through PWIZ-023, the eleven-stage dependency graph, the six-stage connect-existing shortcut, and the exact three-scene Guided Tour.
  - The superseded seven-stage Onboarding flow and five-chapter Guided Tour are explicitly source-lineage only.
  - Legacy provider decisions and warnings remain migration inputs without becoming current stage, command, or readiness authority.
  - No old onboarding record reruns provider, Server, pairing, restore, Project, authentication, or source-control owner work.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Plans/product_onboarding_contracts.schema.json
  - future legacy-to-current durable migration fixture
risk_class: retired_provider_first_choreography_reactivated
reasoning_tier: high
context_scope: retired_first_run_handoff_lineage
implementation_surfaces:
  - Plans/Planning_Wizard.md
node_compile_hint:
  mode: source_lineage_disposition
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0029
  - Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0036
  - Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0037
  - Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0038
  - Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0042
  - Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0045
  - Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0046
  - Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0047
  - Plans/ledgers/v2/pldg-20260701-001-feature-intake/source_shards/onboarding_doctor_user_decisions_20260701.json
  - Plans/ledgers/v2/pldg-20260701-001-feature-intake/source_shards/assistant_provider_wizard_proposal_20260701.json
  - Plans/ledgers/v2/pldg-20260701-001-feature-intake/source_shards/user_accepts_provider_wizard_proposal_20260701.json
  - Plans/ledgers/v2/pldg-20260701-001-feature-intake/source_shards/pmconcept_gui_reference_20260701.json
source_atom_ids: [atom-0029, atom-0036, atom-0037, atom-0038, atom-0042, atom-0045, atom-0046, atom-0047]
decision_refs: [dec-0007, dec-0008]
preserved_exact_tokens:
  - "After the setup, it dumps the user into the planning Wizard page."
  - "Planning Wizard"
  - "Open Planning Wizard"
  - "Skip for now"
  - "Provider setup is not finished. You can still open Planning Wizard, but assistant features may need a provider before they can run."
  - "Set up provider"
  - "onboarding_setup_state"
  - "setup_completed"
  - "setup_skipped"
  - "connected_provider_count"
  - "provider_warning_count"
  - "free_models_reviewed"
  - "health_summary_state"
negative_constraints:
  - Do not restore the four-screen/provider-first proposal as active choreography.
  - Do not make provider or advanced setup a prerequisite for reaching Ready or Planning Wizard.
  - Do not register `cmd.onboarding.*` from retired command-era text; current controls are owner-local typed UI actions.
  - Do not use the raw onboarding transcript or legacy onboarding_setup_state as current Product Onboarding authority.
  - Do not drop retained provider warnings or convert Connected or Logged in into Ready.
  - Do not create WorkNodes, NodeSeeds, executable queues, implementation files, or runtime/build surfaces as part of first-run handoff.
owner_hints:
  - Plans/Planning_Wizard.md
  - Plans/FinalGUISpec.md
  - Plans/Wiring_Matrix.md
  - Plans/Contracts_V0.md
```

## Implementation Readiness Gate Addendum - 2026-07-05

This addendum installs the Planning Wizard buildability gate without creating WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, runtime dispatch, production build tasks, generated governance seal artifacts, or executable PlanCompile artifacts.

### PWIZ-018 - Approve And Build Buildability Gate

```yaml
plan_unit_id: PWIZ-018
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Captured source, plan-complete documentation, PlanUnit indexes, semantic closure, schema existence, wiring JSON
  existence, and validator success are separate preconditions and none of them prove implementation buildability.
  Planning Wizard final review must represent the ladder as Captured != Plan-complete != Buildable. The
  `cmd.planning_wizard.approve_and_build` control is disabled unless
  `Plans/.implementation_readiness/buildability_gate_report.json` reports `buildability_gate_passed=true`.
  When disabled, the final-review state projection must list each currently open blocker family and the exact owner
  docs from the buildability report. `PNC-019` from `Plans/.plan_index/node_readiness_report.json` is a hard disabled
  reason only while the report's node_readiness.hard_disabled projection is true, until executable lifecycle
  certification evidence proves Approve And Build through PlanCompile, Executor intake, activation, Orchestrator
  projection, testing evidence, cancellation/restart, and negative-case rejection. PNC-019 bootstrap authority for
  the compiler/harness/certifier path is not ordinary Approve And Build enablement and must remain disabled for
  product work unless the buildability gate passes.

  That report is about Puppet Master's own plans. It decides whether a build of Puppet Master may offer Approve And
  Build at all. In a build that may, the plan of a user's project is buildable when PWIZ-012 calls it compile-ready,
  and the final review lists that project's own open conditions as the disabled reasons.
gui_related: true
gui_classification_reason: Defines final-review button enablement and disabled reason behavior in the Planning Wizard GUI.
depends_on: [PWIZ-010, PWIZ-012, PWIZ-014, PNC-019, PNC-022]
unblocks: [UIW-009, PG-060]
acceptance_criteria:
  - Planning Wizard distinguishes Captured, Plan-complete, and Buildable states.
  - Approve And Build is disabled whenever buildability_gate_passed is false.
  - The disabled reason lists currently open blocker families and exact owner docs from Plans/.implementation_readiness/buildability_gate_report.json.
  - The production final-review control projects availability and disabled reason through the wiring matrix and cannot emit PlanApproved while buildability_gate_passed is false.
  - PNC-019 appears as a hard disabled reason while node readiness remains blocked_runtime_certification_incomplete.
  - PNC-019 bootstrap authority does not enable ordinary product Approve And Build or suppress open blocker-family disabled reasons.
  - With buildability_gate_passed true, a user's project is held back only by its own open PWIZ-012 conditions, and the disabled reason names them. No report about Puppet Master's plans is written or read for that project.
  - Closed or accepted_risk readiness-blocker rows may remain as historical evidence without keeping Approve And Build disabled.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks are created by this gate.
validation_surfaces:
  - python3 scripts/pm-implementation-readiness.py validate
  - python3 scripts/pm-plans-verify.py validate-implementation-readiness
  - python3 scripts/pm-plan-index.py validate
risk_class: false_buildability_enablement
reasoning_tier: high
context_scope: planning_wizard_final_review_buildability_gate
implementation_surfaces:
  - Plans/Planning_Wizard.md
  - Plans/.implementation_readiness/buildability_gate_report.json
  - Plans/.implementation_readiness/readiness_blockers.jsonl
  - Plans/.plan_index/node_readiness_report.json
node_compile_hint:
  mode: approve_and_build_buildability_gate
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - source_ref:chat:2026-07-05-implementation-readiness-buildability-gate
  - Plans/Plan_To_Node_Compilation.md#PNC-019
preserved_exact_tokens:
  - "Captured != Plan-complete != Buildable"
  - "Approve And Build is disabled unless buildability gate passes"
  - "blocker families and exact owner docs"
  - "PNC-019"
negative_constraints:
  - Do not treat source preservation, schema existence, wiring JSON existence, semantic closure, or passing validators as proof of implementation buildability.
  - Do not allow Approve And Build to emit PlanApproved or create/bind PlanCompileRun while the buildability gate is blocked.
  - Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks from this gate.
owner_hints:
  - Plans/Planning_Wizard.md
  - Plans/Plan_To_Node_Compilation.md
  - Plans/UI_Wiring_Rules.md
  - Plans/Progression_Gates.md
```

<!-- FABLE_REMAINING_ACTION_PLAN_REPAIR_20260708_BEGIN -->
## FABLE Remaining Action Plan Audit-Lineage Notes (2026-07-08)

These rows are preserved as audit-lineage notes only. They do not prove repair by themselves; repaired status requires concrete canonical prose/schema/enum/command/algorithm evidence in this owner doc or an explicit non-repair disposition in `Plans/.audits/fable-20260706/owner_note_closure_fidelity_after.jsonl`. This note creates no WorkNodes, NodeSeeds, queues, runtime artifacts, implementation files, production build tasks, final manifests, or PNC-019 receipts, and it does not mark `buildability_gate_passed` true.

- `registry_line 338` (explicitly_deferred; source line 1145; `sfk-78f02d9a707edd394637f596`): Explicitly deferred: closing this row requires a dedicated owner-doc/schema/detail lane beyond safe non-runtime hygiene; no buildability or runtime proof is claimed here. Source summary: - [CRITICAL] whole doc: every PWIZ unit is prose-only YAML no data schema for PlanningRun, topic map, Planning Context Capsule, or ledger record shape anywhere.
- `registry_line 339` (explicitly_deferred; source line 1146; `sfk-9fb886bd6cf16ee54c7e1f0e`): Explicitly deferred: closing this row requires a dedicated owner-doc/schema/detail lane beyond safe non-runtime hygiene; no buildability or runtime proof is claimed here. Source summary: - [CRITICAL] L1075-1139 (PWIZ-013): topic card states (11 named) have no transition table, trigger events, or command/IPC names.
- `registry_line 343` (explicitly_deferred; source line 1158; `sfk-dfcc395f84654bcabdfbe6aa`): Explicitly deferred: closing this row requires a dedicated owner-doc/schema/detail lane beyond safe non-runtime hygiene; no buildability or runtime proof is claimed here. Source summary: - [HIGH] whole doc vs Planning_Wizard.md's later ledger addenda: describes an AGENTS.md/Codex-thread workflow that appears superseded by more detailed, differently-worded later addenda not marked stale/retired.

## FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

This addendum repairs non-runtime Planning Wizard rows without creating WorkNodes, implementation files, runtime artifacts, or PNC-019 evidence.

- Repairs `sfk-78f02d9a707edd394637f596`: `PlanningRun` fields are `planning_run_id`, `project_id`, `topic_map_ref`, `context_capsule_ref`, `ledger_ref`, `state`, `created_at_utc`, and `updated_at_utc`. `PlanningContextCapsule` fields are `capsule_id`, `source_refs[]`, `constraints[]`, `open_questions[]`, `accepted_defaults[]`, and `redaction_profile_id`.
- Repairs `sfk-9fb886bd6cf16ee54c7e1f0e`: topic card states are `new`, `active`, `needs_user`, `answered`, `accepted`, `deferred`, `blocked`, `superseded`, `compiled`, `sealed`, and `retired`. Commands are `cmd.planning.topic.open`, `cmd.planning.topic.answer`, `cmd.planning.topic.accept`, `cmd.planning.topic.defer`, and `cmd.planning.topic.supersede`.
- Repairs `sfk-4dcdcb5c0b63f442e90451bb`: PWIZ-010 consumes the CAS/idempotency mechanism owned by PWIZ-014; duplicate CAS prose in PWIZ-010 is source-lineage only.
- Repairs `sfk-dfcc395f84654bcabdfbe6aa`: `Plans/Bootstrap_Planning_Migration.md` is legacy migration workflow lineage. Current Planning Wizard + ledger addenda own the live PM ledger conversational flow.

<!-- FABLE_REMAINING_ACTION_PLAN_REPAIR_20260708_END -->

## PMConcept6 Concept Promotion Addendum - 2026-07-11

This addendum promotes user-approved PMConcept6 concept behaviors into canonical PlanUnits. `Concepts/pm6-build/**` remains illustrative source-lineage only per `Plans/usage-feature.md`; this addendum creates no WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, runtime artifacts, generated governance artifacts, or production build tasks.

### PWIZ-019 - Embedded Assistant Chat Instances In Wizard Workspace

```yaml
plan_unit_id: PWIZ-019
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Planning Wizard and PRD Builder workspaces embed Assistant Chat instances per topic conversation and per PRD discovery interview. Each embedded instance is the same Assistant Chat component and message pipeline as the global chat panel, rendered from one template and state source in a chrome-reduced embedded mode: the message stream, composer, and quick-reply chips remain, send stays gated by conversation state, and panel-level chrome such as the thread rail, thread search, issues and worktree indicators, persona and model selectors, the mode strip, and panel toggles is omitted. Stream, footer, and suggestion content resolve per thread, and context boxes are thread-scoped. Embedded instances are additive: the separate global Assistant Chat side panel remains the canonical global chat surface, so embedding inside the wizard workspace does not replace or remove the separate chat side panel.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: [PWIZ-013, F3-131, F3-357]
unblocks: []
acceptance_criteria:
- Wizard topic conversations and PRD discovery interviews render embedded Assistant Chat instances backed by the same component, template, and state source as the global chat panel.
- Embedded mode omits the thread rail, thread search, issues and worktree indicators, persona and model selectors, mode strip, and panel toggles while keeping the message stream, composer, quick-reply chips, and gated send.
- The separate global Assistant Chat side panel remains available while embedded instances are active.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this unit.
validation_surfaces:
  - scripts/pm-plan-index.py
  - scripts/pm-shard-plans.py
risk_class: owner_drift
reasoning_tier: standard
context_scope: planning_wizard_embedded_chat_instances
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/FinalGUISpec.md
- Plans/assistant-chat-design.md
node_compile_hint:
  mode: wizard_embedded_assistant_chat_instances
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:concept:pm6-build-2026-07-11
- Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)
- Plans/FinalGUISpec.md#F3-420
- "DL-260 source lineage only (no product selector or implementation obligation): #chatPanel named the concept global chat container; embedding remains additive to the separate global Assistant Chat side panel."
source_atom_ids: []
decision_refs:
- dec-2026-07-11-pm6-concept-promotion-planunits-seal
correction_refs: []
preserved_exact_tokens:
- Assistant Chat
- embedded
- quick-reply chips
negative_constraints:
- Do not replace or remove the separate Assistant Chat side panel; embedded instances are additive to the separate panel surface.
- Embedded chat chrome must not require arbitrary-content backdrop blur or SVG filters; color styling must be precomputed rather than runtime color mixing, and any glass treatment uses a single blur over a known wallpaper as a pre-blurred asset.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/FinalGUISpec.md
- Plans/assistant-chat-design.md
```

## PMConcept6 Shell Sweep Addendum - 2026-07-16

This addendum promotes user-approved PMConcept6 wizard replay control into canonical PlanUnits. `Concepts/pm6-build/**` remains illustrative source-lineage only per `Plans/usage-feature.md`. This addendum creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

### PWIZ-020 - Replay Planning Flow Control

```yaml
plan_unit_id: PWIZ-020
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Planning Wizard exposes a user-facing control labelled Replay planning flow that rewinds the wizard view to its intake stage so the user can watch or re-drive the planning flow presentation from the beginning. Replay is view-local: it replays the wizard presentation over already-recorded planning state and does not touch live execution or governance state. The live PlanningRun, ledger records, approvals, and any PlanCompileRun are unaffected; replay performs no ledger mutations, requires no re-approval, and creates no new compile. Leaving replay returns the user to the current live wizard state without loss.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: [PWIZ-013, PWIZ-014]
unblocks: []
acceptance_criteria:
- A control labelled Replay planning flow rewinds the wizard view to its intake stage and replays the planning flow presentation.
- Replay leaves the live PlanningRun, ledger records, approvals, and any PlanCompileRun unchanged, with no ledger mutations, no re-approval, and no new compile.
- Replay state is view-local, and exiting replay restores the current live wizard state without loss.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-shard-plans.py --check
risk_class: owner_drift
reasoning_tier: standard
context_scope: planning_wizard_view_replay_control
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/FinalGUISpec.md
node_compile_hint:
  mode: wizard_view_local_replay_control
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_ref:concept:pm6-build-2026-07-11
- Concepts/pm6-build (PMConcept6 demo; source-lineage-only per Plans/usage-feature.md)
- Concepts/pm6-build/parts/16-page-wizard.part.html
- Concepts/pm6-build/parts/29x-pm6-js-wizard.part.html
- Plans/Planning_Wizard.md:30
- Plans/Planning_Wizard.md#PWIZ-014
source_atom_ids: []
decision_refs:
- dec-2026-07-16-pm6-shell-sweep-promotion-seal
correction_refs: []
preserved_exact_tokens:
- Replay planning flow
- intake
- view-local
negative_constraints:
- Replay must not mutate ledger state, re-trigger approvals, or create PlanCompileRuns; it is a view-local presentation replay.
- Replay must not rewind, fork, or invalidate PlanningRun, topic, approval, or Approve And Build currentness state.
- Wizard replay chrome must not require arbitrary-content backdrop blur or SVG filters; color styling must be precomputed rather than runtime color mixing, and any glass treatment uses a single blur over a known wallpaper as a pre-blurred asset.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/FinalGUISpec.md
```

## PMConcept7 Concept Promotion Addendum - 2026-07-23

This addendum records ownership boundaries from the user-approved PMConcept7 concept pass (ChatGuiUpdates2 workstreams, revs 4-9.2) and promotes no new PlanUnits in this document. `Concepts/PMConcept7.html` and `Concepts/ChatGuiUpdates2.md` remain illustrative source-lineage only. Workspace runhead presentation is owned by `Plans/FinalGUISpec.md` (F3-470): the runhead is one line carrying the project title, the state/PRD chip, and the Replay control, with no PlanningRun/revision/seed meta line in the header. PlanningRun identity, revision, and seed remain data-model canon in this document, the Approve And Build CAS/currentness payload is unchanged, and run identity fields may surface in inspector or rail projections rather than the header one-liner. This addendum creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

## Named Plan consumer scope (2026-09-27)

Planning Wizard consumes the `NamedPlan` owner in `Plans/Named_Plan_System.md`. Its Project-aware Plan switcher and New Plan use the existing `cmd.named_plan.open` and `cmd.named_plan.create` routes. One selected Plan scopes the current primary PRD, PlanningRun, approved pack, compile and Goal lineage; it does not turn their owner state machines into a new Wizard state machine. Selecting another Plan restores its last route, tab, filters, inspector, scroll and focus without cancelling or pausing other Plans' work. A missing Plan is an explicit no-Plan state, never the currently focused run inferred as authority.

Before opening, approving, compiling or handing off a Plan-scoped child, the Named Plan owner's authoritative child resolver validates the explicit Project/Named Plan pair and exact child kind, ID, revision and content/currentness hash against the actual child-owner record and aggregate current/historical membership. A same-Project child belonging to another Plan, an orphan, stale revision/hash or wrong kind is rejected. Existing approval CAS and child-owner permissions remain required; navigation and a matching opaque reference do not satisfy these checks. Historical child inspection cannot authorize mutation of the current child. The same resolver governs PRD Builder, Plan Compile and Orchestrator; `Plans/prd_planning_runtime_contracts.json` carries their shared consumer binding.

## Product Onboarding and Guided Tour owner addendum (reconciled 2026-09-10)

This addendum supersedes PWIZ-017's four-screen/provider-first choreography and the 2026-08-31 seven-stage Onboarding and five-chapter Guided Tour proposal. PWIZ-021 through PWIZ-023 retain their PlanUnit identities and source refs while carrying the current design below. Product Onboarding is a distinct pre-application state machine owned here; Installation/Deployment, Server Claim/Bootstrap, Discovery/Pairing/Remote Access, provider installation/authentication, Project registration/content movement, Source Control, updates, backup/restore, and Doctor retain their own engines. Planning Wizard receives the final setup handoff but is not the Onboarding state store. `Plans/product_onboarding_contracts.schema.json`, `Plans/guided_tour_contracts.schema.json`, and their fixtures are downstream machine-contract consumers: Onboarding's predecessor seven/nine-stage and no-current-`simple_path` values and both predecessor tour controllers are migration inputs, not current authority. For Guided Tour, the September 3 correction below and PWIZ-023 own Chat-first/Planning-final, default restoration or explicit Keep, and safe-step resume. The tour schema materializes these static obligations through its closed Project-v3/application-v1 terminal-result union; historical Project results retain their exact shape, and the application result returns to No project chat on its captured Server/thread. Predecessor v2 values cannot override current obligations, and schema validity does not prove a durable adapter or native recovery.

### Product-design law — September 3 draft-first correction

Product Onboarding is a short, calm interruption of the live application, not a full-page substitute application or a provider-first gate. It uses one bounded modal over a theme-aware input-blocking scrim, clear outer margins, one dialog accessibility surface, focus containment, and exact Close/Escape return. Branches replace its interior; they do not create nested dialogs or duplicate owner Settings managers. The look choice's Adjust NieR button follows the same rule: it opens the Settings-owned NieR Mode editor itself as a panel inside the modal, and NieR choices made there stay a preview until the look is committed (`Plans/FinalGUISpec.md#F3-598`). The look the window starts in follows the start request's `source_surface` (DL-153): `first_run`, the window opening by itself because no Project exists yet, uses the Settings-resolved look from the first frame, with Basic Dark only as bundled fallback or pre-claim ephemeral state; `settings_rerun`, Run Onboarding Again, starts in the look on screen, NieR Mode included, preselected; neither changes a stored value (`Plans/FinalGUISpec.md#F3-520`). DL-257/Q22: the five-family look choice, its Adjust control, the header’s Look menu and the editor panel emit `ui.onboarding.choose_look`, a preview that dispatches no `cmd.theme.*` and no Settings transaction; the look is written only through the single Settings owner at its explicitly resolved admissible level; any Project own choice is applied at Project commit, and a Later/app choice never fabricates Project storage. Each scene has one dominant action and concise adult-language copy. DL-259 H2/FF-20: PWIZ-024’s New, Existing and Restore groups remain visible, with Existing’s local/online/device subchoices joined beneath that selected card; other secondary choices use progressive disclosure. Introduce Git, Jujutsu, service names, NAS, SSH, account details, and topology only when the selected path makes them useful. Advanced detail is optional and consumes the exact owner surface with return context.

The semantic dependency graph is owned once by `Plans/product_onboarding_contracts.schema.json#/$defs/main_stage_order`. Its eleven ordered stages are:

1. `welcome` — explain the outcome; offer Get Started and visible Skip.
2. `simple_path` — choose ordinary guided setup or connection to an existing Puppet Master; choosing changes only local state.
3. `first_project` — show New, Existing and Restore; Existing opens its joined local/online/device choices. Preserve the four semantic source intents and record source/name/destination intent without creating a Project or folder (DL-259 H2/FF-20).
4. `source_control_setup` — local Safe History and an optional online copy are independent. Show only relevant source choices and, when necessary for the chosen source, the bounded just-in-time source-account flow below.
5. `server_storage_client` — independently resolve where work runs, where files live, and the current Client; validate selected locations without moving or creating content.
6. `remote_access_setup` — record the relevant private access plan or an explicit skip; do not claim a route already exists.
7. `review_setup_plan` — show the chosen source-to-destination/work-computer route, name, settings-copy summary, source-account state, privacy consequences, skips, and unresolved checks. Edit returns to the affected draft choice and retains later choices that remain valid. The final context-specific Create Project, Add Project, or Restore Project action confirms the exact current draft; it is the one Project commit boundary.
8. `automatic_preparation` — observe the selected existing owner command and its required child results after the commit click. The Project becomes usable only from its actual listed/persisted owner result and receipts; acceptance alone is not completion.
9. `provider_setup` — with that actual committed Project in context, offer Choose what powers Puppet Master. Reuse detected usable accounts and copied routes first; Project-bound AI provider work follows Project commit; the explicit N15 Later route uses application scope on the named Computer.
10. `free_models_setup` — offer the explicit optional Set Up Free Models continuation after the paid-provider prompt, including after Skip. It stays inside Onboarding and delegates to the existing underlying provider/account/model owners.
11. `ready` — present the truthful handoff, Enter Puppet Master, and optional Guided Tour. It does not certify skipped/failed work or start Goals, Plans, agents, provider requests, or builds. With a committed Project, Enter Puppet Master without the Tour and successful Tour completion open Planning Wizard. Without one, both land in a No project chat on the named Computer. This explicitly supersedes the September 3 packet's normal-finish Assistant Chat default. Planning Wizard itself requires a real Project and, for Plan-scoped child work, the actual Named Plan binding. A no-project finish never opens a fake practice Project or starts Wizard/PRD/Orchestrator work.

These are dependency stages, not a requirement to render eleven equally complex screens. Hide irrelevant controls, not prerequisites; progress describes the actual applicable journey. `connect_existing_stage_order` retains the exact six-stage welcome/simple_path/remote_access_setup/review_setup_plan/automatic_preparation/ready shortcut. It does not fabricate a first Project or silently execute omitted setup. An explicit `project_disposition=deferred` on the guided path uses `deferred_project_stage_order`, leaves `project_id` and commit proof absent, and admits provider_setup and optional free_models_setup on the named Computer under application scope. The closed application_provider/application_free_models phases carry app_auth_binding_ref to the actual Multi-Account AppFirstTimeAuthBindingV1; the existing account owner, current reviewed draft, named Server/Host/Environment, initiating active Client and exact return must join before dispatch. Historical postcommit_provider/postcommit_free_models request and result branches keep their Project binding. Skipping AI requires no sign-in and cannot claim readiness. Do not turn later/Skip into a fake Project identity or a provider-readiness claim.

### Reversible draft, Settings-owned copy, and precommit source access

The durable session stores one closed setup_draft choice snapshot, not merely an unresolved pointer or a raw plan body. Its canonical bytes, draft identity and revision match the queued/reviewed plan binding; continuation/return projections keep references rather than duplicate the choices. The durable draft has its own `project_draft_ref` and revision, separate from any `project_id`, and remains `planned_only=true`, `applied=false`, and `project_created=false`. Before commit it may cache selections, read current Project metadata, browse folders/source listings, validate names/paths/permissions/free space/reachability/compatibility, resolve Server/storage/sync choices, and render Settings-owner transfer previews. Bounded owner reads and selected-source authentication are explicit exceptions to the predecessor blanket no-owner-work-before-Review rule. They do not permit destination creation/population, history initialization, repository creation, clone/import, Settings apply, Project sync/backup binding, or broad provider/agent work.

Start like another Project? appears only while creating a new Project and at least one eligible existing source Project is available; opening an already registered Project, connect-existing and Project Later do not offer or apply a copy. Your usual settings is the default, and eligible Projects are ordered by recent use and compatibility. A selected source renders a short Settings-owned preview; Advanced: choose what to copy optionally opens the same canonical category selector. Onboarding never owns a second group list or copy engine. `SSYS-007` and `SSYS-036` own exact eligible IDs, source and draft revisions, proposed values, provenance, exclusions, explicit-choice precedence, validation, expiry, destination rebind, rollback and readback. New explicit Project choices win over copied defaults. Accounts/routes copy only where that contract permits; credentials stay with their owner. An account unavailable on the selected Host retains the intended route and a truthful later setup action, never an invented replacement. Files, history, Goals, Plans, and later source changes remain independent.

`ui.onboarding.open_owner_flow` before commit requires a current `onboarding_precommit_authorization`, an exact owner request/hash, selected source, draft/revision, permission/capability/consent refs, Server/Host/Environment, initiating active Client, return focus, expiry, and continuation generation. `owner_phase=read_only_preflight` permits only the admitted read-only owner request. `owner_phase=selected_source_auth` permits only authentication or verified official-page navigation necessary for that selected source. It does not open the full provider manager or ask about unrelated AI accounts. The owner must validate actual request semantics and authenticate the referenced fences; a structurally valid authorization value is not authority.

Source sign-in and official signup-page navigation reuse `cmd.auth_profile.sign_in` and `cmd.auth_profile.open_official_page`. The Auth owner supplies the narrowly bounded first-time source variant in `MACS-005` when no account/profile exists and the route requires no external CLI. It allocates real account/profile identity only after verification. Do not fabricate an installation, account, or Project to satisfy an older request schema. `cmd.integration.connection.add` and shared `cmd.authentication.start` currently require a real Project context and are not precommit shortcuts. Project-scoped connection activation/binding remains in the approved owner chain after identity reservation. Protected authentication remains human-only, ephemeral, non-recordable/non-inspectable, secret-owner controlled, and bound to the initiating active Client.

### Optional Azure team-project external handoff

For the selected Azure source, Advanced offers Create a team project on Azure DevOps separately from creating a repository inside an existing team project. `ADO-008` owns this human-only external administration handoff. Reuse `ui.onboarding.open_owner_flow` with `cmd.auth_profile.open_official_page`, the selected-source authorization and an exact owner-verified organization/collection route. Opening or returning from the page proves no creation, authentication, permission, or readiness. PM neither fills the provider form nor issues a team-project create API request. The user explicitly refreshes the project list on return; only a fresh provider resource with the exact host/account/container, project GUID and supported Git kind can become the draft selection. The draft revision/currentness fences reject stale or cross-instance returns. Unsupported routes retain an explicit unavailable reason and the local Project/skip-online path. No Project identity is fabricated to satisfy the precommit route.

### One reviewed owner commit, then simple provider setup

Before enabling the final commit, revalidate stale source, path, account, Server, permission, capacity and compatibility checks and the Settings draft preview. Explain the exact changed choice instead of clearing unrelated draft work. The visible commit routes through Project System §3.1's existing exact command mapping, not `cmd.project.create`, a new Onboarding command, or a second generic wrapper. The Project-owned `onboarding_setup_binding` binds the reviewed plan/hash, draft identity/revision, explicit commit consent, preflight and optional Settings preview. Git clone, Jujutsu clone, SSH source and restore keep their distinct child owners and terminal receipt chains.

After the click, Project System may reserve the real never-reused identity needed by child owners. It lists the Project only after all required content/history/configuration/Settings work and readback have settled under the same commit, or rolls back/reports recovery failure without a half-ready row. Progress names the actual current phase; no percentage exists without an owner denominator. Idempotent replay returns the original owner result rather than creating another Project. The Project-owned `project_setup_commit_binding` is a read model over actual `ProjectActionResult` and terminal receipts, not a new physical receipt family or an Onboarding-written success flag.

If a remote repository was created and a later step fails, `automatic_preparation` keeps observing the same owner operation and presents the retained recovery truth under the PJCT-007 generic composition: a notice naming the repository with Continue Setup, Open Repository, and Delete Repository. The user-facing name is repository; packet wording for the notice is source lineage only, not frozen copy. These are projections of the Project recovery result, not new local actions: Continue Setup is enabled only with the explicit Project-owned recovery/resume transition and owner-resolved typed join to the original operation, reviewed draft, verified create result, and settled/remaining effects, contracted in the Project action family as `cmd.project.resume_creation` with a `creation_recovery_resume_binding`; the owner compares actual retained fields server-side and client booleans never grant authority. Exact replay only re-observes the original result and never resumes, and a resume carries a fresh attempt identity bound to the original recovery, with exactly one active attempt per recovery. Owner resume eligibility stays distinct from effective dispatch availability: a verified created remote alone never makes Continue Setup available, and it stays visible but unavailable until current draft, permission, recovery claim, central registration, wiring, and handler availability all hold, or while another attempt holds the claim; Open Repository is enabled only on the verified binding and dispatches `cmd.forge.repository.open_in_browser`; Delete Repository is separate explicit destructive intent consumed from the Forge FGI-021 `cmd.forge.repository.delete` admission with its exact currentness and target-bound confirmation — never automatic, never part of Continue Setup, never Project-local, never while the remote effect is unknown, never on provider-scope reuse. While the remote effect is unknown only reconciliation runs: no repeat create, no delete, no inferred identity. The exact GitHub case consumes PJCT-008/GI-042. PJCT-010 supplies the separate create/fork chains and receipt joins for the other admitted originals; new_local never claims a remote effect. No silent re-create and no silent delete occur. Back still cannot uncreate anything; Close/resume re-observes the same owner operation/dedupe identity; provider setup still waits for the actual commit binding.

`provider_setup` uses that exact binding and actual Project ID on a Project-committed journey; N15 Later instead carries explicit application scope, null Project and the selected Server/Computer/Host/Environment. Show verified usable accounts automatically as Ready, prioritizing copied routes, then a small set of relevant choices with See all providers/search. Start with one account; Add another account is secondary. Keep distinct subscription/API billing pools visible in ordinary language, but never ask the user to choose SDK, ACP, bridge, headless mode, protocol, or telemetry adapter. Multiple internal adapters sharing one credential remain one visible account.

Detection is bounded/cached and prioritized by the selected Execution Host, copied routes, and likely installed products. Compatible installation plus usable credentials is verified and connected automatically; missing/expired credentials expose Sign In or Enter API Key. Only a selected canonical route requiring an external vendor CLI/host binary exposes explicit Install. It uses the vendor's official method, exact selected Host/Environment, provenance and compatibility verification before authentication; no silent first install or bundled CLI is inferred. Shipped SDK/bridge/runtime dependencies and API-only paths expose no provider-CLI Install control. The current provider/account catalog remains authoritative, not a second hard-coded Onboarding list. Ordinary actions Connect, Use This Installation, Use This Provider and Open Installer are absent.

Ready is derived from actual current owner account/route/entitlement/permission/capability and availability facts, not credential presence, cached installation, a timer, or UI selection. Usage may be exact, estimated, or unavailable; PM-observed usage does not become exact provider allowance. Multi-account setup never globally signs another account out. Remote install/auth still targets the selected Host and returns safely through the authorized Client. Free Models consumes `MS-118` through `MS-122`, preserves paid-first defaults and explicit saved top-10 ordering, and never creates its own credentials, silently reorders the list, or revives `cmd.onboarding.free_models.*`.

### Typed actions, persistence, and owner routing

The exact fourteen local IDs are `ui.onboarding.start`, `ui.onboarding.next`, `ui.onboarding.back`, `ui.onboarding.close`, `ui.onboarding.skip`, `ui.onboarding.defer`, `ui.onboarding.open_details`, `ui.onboarding.more_ways`, `ui.onboarding.choose_simple_path`, `ui.onboarding.open_owner_flow`, `ui.onboarding.run_automatic_preparation`, `ui.onboarding.choose_first_project`, `ui.onboarding.finish`, and `ui.onboarding.choose_look`, which DL-153 added and DL-257/Q22 now applies to the five-family look choice, its Adjust control, the header’s Look menu and the NieR editor panel (intents `choose_look`, `toggle_look_menu` and `toggle_look_editor`; `preview_nier` is retired by Q22, with a closed `look_choice`). The session stores the selected family/mode and retained Adjust values in its existing optional closed `look_choice`; there is no independent `nier_mode` field or pending separate NieR field (Q22). New choices and phase fields use these same typed requests/results; no peer `cmd.onboarding.*`, help, provider, free-model, draft-commit, or Project wrapper command is introduced. A local choice/disclosure is not owner dispatch. Each explicit owner action has one exact existing command/owner route and its current permission/idempotency/return binding.

The v2 session, continuation, request/result, projection and migration contracts own phase persistence. They preserve path, applicable stage/history, draft identity/revision, queued/reviewed plan/hash, active owner phase, actual commit binding, provider/free-model progress and owner-result refs, continuation generation and exact focus. `pm.product_onboarding.action_result.v2` remains `applied|disabled|rejected` with closed local effects. Every local result has `owner_mutation_claimed=false` and no production receipt; actual effects and receipts belong to the owner result referenced by the continuation. Disabled/rejected actions dispatch nothing. Same-frame acknowledgement is not owner completion.

Before commit, Back edits the reversible draft. During a pending owner commit, cancellation/recovery is owner-controlled. After commit, Back never returns to an uncommitted draft or uncreates the Project; Free Models may return to provider setup, while later Project edits use the existing Project/Settings owner. Close/Escape persists a resumable non-completed session and returns focus. Skipping an optional provider phase is distinct from skipping the whole session. The visible escape copy is Skip, Close, and Skip Tour; retained `ui.onboarding.defer`/Do this later compatibility preserves the exact continuation without an extra mandatory visible action. Resume restores the draft before commit, or the unfinished provider phase with the same actual Project after commit. Reopening, rerunning, closing a branch, Client loss and navigation never replay or cancel completed owner work by implication.

Inline SVG `?` controls reuse `ui.onboarding.open_details`: stage disclosure uses `toggle_stage_details` with null scope/selection, and choice help uses `toggle_choice_explanation`, exact current stage, stable help-topic ref and expanded state. Both are ephemeral, same-stage, owner-route-free, keyboard reachable and accessibility linked; they persist no session and expose no protected content.

`pm.product_onboarding.automatic_preparation_owner_projection.v2` observes the approved Project/setup owner chain, not broad provider setup. It fences the exact reviewed revision/hash and next projection generation; stale/out-of-order work cannot replace a current projection or advance. Close/resume/reload re-observes the same owner operation/dedupe identity. Browser-concept fixtures are not production owner work, readiness, native execution, or receipts.

Durable state contains the closed bounded setup_draft user-choice snapshot, stable identities and owner refs, never raw keys/tokens/codes, authentication URLs, profile roots, transcripts, protected browser content or copied secrets. SP-252 consumes the existing onboarding_state family under its v3 session key with a deterministically bundled v2 owner value; this changes no physical-family/retention denominator and proves no native store or migration. Standalone authorization/preview/commit-binding values do not register physical families. Migration retains four-screen, five-stage, seven-stage and now nine-stage inputs only as lineage. Uncommitted drafts return to a fresh unconfirmed review; already committed rows resume provider setup only after their exact actual Project commit/owner refs are revalidated and recorded per-row in the disposition manifest. The migration's global null-review defaults describe unresolved drafts and do not fabricate approval for committed rows. Exact source/disposition/stage/path/committed-resume counts and the sole Storage migration receipt are mandatory; `owner_work_replayed=false`.

### Motion, responsiveness, Slint portability, and accessibility

The motion storyboard is restrained and cinematic: the interruptible opening hero assembles the Puppet Master identity into the workspace and settles once in approximately `1.2-1.5 seconds`; step transitions use `420-560 ms`; element choreography uses a `60-80 ms` stagger; microinteractions use `120-220 ms`; and the success moment settles in approximately `700 ms`. These durations describe visual completion only: every action acknowledges in the same frame, input is enabled immediately, and navigation never waits for animation. Use bounded opacity, translation, scale, clipping/masking, and vector layers with continuity of position and visual focus between stages. All transitions are interruptible, reversible, resize-safe, theme-switch-safe, and finish immediately at the correct semantic state on navigation, suspension, or interruption. The outgoing visual layer is always inert, stripped of duplicate IDs, and excluded from the focus census while it animates. Friendly, Basic, and Glass use distinct material-appropriate cinematic easing; Retro uses dedicated deliberate stepped opacity/translation keyframes, hard cuts, and compact pixel/terminal-style reveals without scale choreography. While NieR Mode is painted over Basic, its onboarding preview included, a NieR direction replaces Basic's: stepped ink motion with no glow, the NieR ink marionettes and the NieR touches of its installed parts, and its hero moments follow `Plans/FinalGUISpec.md#F3-598`, which does not hold input for them. With NieR Mode off, the wake, the act card and the curtain call take the painted family's own style, Basic's drafting sheet, Friendly's paper theatre, Glass's light lab or Retro's arcade, the same in its Light and Dark variants (`Plans/FinalGUISpec.md#F3-600`, DL-153); all five styles share one trigger, end state, snap to that end state and sound path (`Plans/DRY_Rules.md#DR-056`), and none holds input. Decorative work stops when hidden/off-screen. Reduced Motion uses an immediate state change or a very short opacity settle while preserving hierarchy; low-resource mode removes ambient/prewarm work without removing choices or receipts. These essentials must be portable to Slint 1.17.1 properties, models, timelines, transforms, opacity, vector shapes, and clipping; DOM measurement, browser physics, Canvas/WebGL, heavy SVG filters, or blur-dependent storytelling cannot be required.

Every stage has a programmatic heading, path-correct progress derived from the applicable eleven-stage dependency graph, explicit deferred-project path, or six-stage connect-existing shortcut, concise description, one primary action, keyboard-reachable secondary action, persistent Back/Close/Escape semantics, visible focus, non-color state, and an announcement for async phase changes. Focus never moves because a background projection refreshes. Long/localized copy wraps without clipping; narrow layouts stack visually distinct choices while preserving primary-before-secondary order. A screen reader receives stage, decision, review-confirmation boundary, current owner work, wait reason, errors, and return outcome without decorative narration. Inline SVG help controls have stable accessible names and descriptions and never rely on hover alone.

### Guided Tour real-application contract — September 3 newbie-first correction

Guided Tour teaches through successful actions in this exact chapter order: Assistant Chat/Teacher -> workspace -> Planning Wizard. This accepted September 3 correction supersedes the September 1 Usage-first/Chat-final film and its no-resume/keep-Chat terminal rules; it does not revive the older five-chapter controller. It runs in the real application, never a tooltip carousel or parallel demo. The top controls contain `ELI5`, `Pause`, and always-available `Skip Tour`. A brief comfort introduction explains ELI5 and the Settings-owned Reduced Motion preference without becoming a separate chapter or requiring a Settings detour. ELI5 changes explanation detail; Guided Tour MUST NOT invent a separate Reduced Motion toggle.

The current chapter IDs are `chat_teacher`, `workspace`, and `planning_wizard`; stable step IDs belong to those chapters, with an optional non-action introduction. Assistant Chat opens first through its existing shell control. The learner selects Teacher, sends the supplied question `What happens before Puppet Master changes my files?` through the real composer, sees the local answer stream in that same conversation, and then sees that same answer in simple words through Explain this reply simply (`cmd.chat.eli5.explain_reply`), which adds one extra, simpler reply after the example answer and leaves the original reply unchanged; the callout then points to the quick dot by the message box, which makes later replies simple, because switching ELI5 never rewrites or regenerates a reply (DL-126, ACD-484). The thread is labeled `Guided example`. The simpler reply uses clearer adult language, shorter structure, and less assumed knowledge; forced analogies or baby talk are not required. The real Chat owner owns the messages and reply; the Tour controller stores refs, not chat content. Normal Chat send and ELI5 retain their domain owners; a local tour fixture must never fall through to a provider-backed send or claim a production receipt.

Amended 2026-10-09 (DL-180): the move-or-dock-chat step retires; the workspace chapter teaches panels (PWIZ-035).

Amended 2026-10-10 (DL-186): the widget action is now adding the Usage widget Upcoming resets to the Home dashboard and then moving or resizing it there; the old Home widgets and their Approval queue practice are gone (PWIZ-035).

Workspace practice explains page navigation and panels, then follows PWIZ-035: open from the plus menu, open a file from the rail, split by drag, and add Upcoming resets. Chat stays a fixed column (F3-637). Amended 2026-10-17: the Chat move or dock step is retired. Manual practice and `Show Me` use the same mounted owner handler and success predicate. Every important action first brings its target into view, explains one outcome, offers Try it and visible Show Me, and acknowledges the observed result. Show Me adds interruptible pre-cue, visible travel, destination reaction, and settle around that handler; timers, narration, screenshot substitution, a second mutation implementation, and generic Next never satisfy an action checkpoint.

Planning Wizard is about half of meaningful actions and meaningful dwell time. Amended 2026-10-17 (DL-230, Jared): the bar is that Planning is about half of the tour's actions and time (it read: at least half); the accepted 20-step tour, Planning at 44 percent of actions and 49 percent of dwell, meets it. Jared will redo the tour completely once chat is rolled in and the Planning Wizard is redesigned, so no other tour work is planned until then. It opens through its visible route; the local book-club practice goal becomes three outcomes (next meeting, current book, how to join). The learner answers who may update the meeting and book, can read why shared sign-in/editing depends on that answer, reviews outcomes/decisions/assumptions/unresolved choices, and edits one answer. Only the affected shared-access consequence changes; unaffected outcomes retain their identity and position. `I’m not sure yet` remains unresolved, never an implicit denial of shared access or a completed decision. The current real Wizard names and modes apply; example controls are scoped fixtures, not a replacement planning engine. Finish removes the practice surface and starts no live work, landing on the real Planning Wizard with the committed Project selected when one exists, otherwise in No project chat on the named Computer (DL-287). Tour completion does not grant approval or create a second approval fence.

The exact current typed tour actions are `ui.guided_tour.start`, `ui.guided_tour.next`, `ui.guided_tour.show_me`, `ui.guided_tour.back`, `ui.guided_tour.pause`, `ui.guided_tour.resume`, `ui.guided_tour.skip`, `ui.guided_tour.focus_route`, `ui.guided_tour.toggle_eli5`, `ui.guided_tour.finish`, and `ui.guided_tour.replay`. `focus_route` changes only the mounted application's visible page/focus; `show_me` orchestrates the current action rather than becoming its domain command. `next`/`back` move through valid story state but cannot satisfy required practice. `finish` carries the layout disposition, defaulting to `restore`; `keep` requires an explicit user selection, never an inferred default. This parameter does not revive separate `ui.guided_tour.restore_layout` or `ui.guided_tour.keep_layout` actions. Those predecessor tokens and `ui.guided_tour.toggle_reduced_motion` remain retired. Assistant Chat reuses `cmd.persona.select`, `cmd.chat.send`, `cmd.chat.eli5.set` (the quick dot), and `cmd.chat.eli5.explain_reply` (DL-126); concept-local `ui.assistant_chat.select_persona`, `ui.assistant_chat.send`, and `ui.assistant_chat.toggle_eli5` must not become competing production commands. The Tour bar's Look menu and sound control are shared chrome, not tour actions: their changes compose `cmd.settings.transaction.preview` then `cmd.settings.transaction.apply`, and Adjust NieR opens the NieR Mode editor through `ui.settings.nier_editor.open` (`Plans/Settings_System.md#SSYS-043`, DL-153).

At start, Guided Tour captures stable owner refs for the pre-tour layout and Chat state (thread/selection, exact placeholder, draft, and focus), keeping docked and undocked views on shared state. Skip cancels tour choreography, restores the captured layout/Chat state, and returns focus to the initiating control or restored page heading without leaving a partial draft. Finish restores temporary state by default, or retains the demonstrated layout only after explicit Keep selection, then lands on Planning Wizard if a real Project exists, otherwise in the No project chat on the selected Computer. While any restore runs, the application's own notices about it (a widget removed, a persona applied from the next turn) stay quiet in every look, and the Tour's own closing note says what was put back (`Plans/FinalGUISpec.md#F3-521`, DL-153). Restoration failure is recoverable and cannot be reported as completed. Close/reload can resume the last safe step using a bounded checkpoint of session/Project/step identities, completed predicates, layout-owner snapshot ref, effective explanation mode, and revision; it stores no raw conversation, credential, or transient animation geometry. Resume revalidates owner state and returns to the earliest unsatisfied prerequisite without replaying domain work. Pause stops decorative work/subscriptions; Replay starts a fresh session. The layout owner keeps the restoration basis behind the checkpoint's snapshot ref (layout, dashboard placement, page, thread, persona, and explanation mode, never composer text), so a reload can still resume, and Skip or Finish after a reload still restores; the composer is then left as it is. A checkpoint that cannot be revalidated (another Project, a missing thread, an unresolvable snapshot ref) first restores whatever of its basis is still resolvable, never adopting the temporary arrangement as the new starting point, then starts a fresh session and says so, naming the layout when it could not be put back, rather than stopping at a recovery panel; only a restoration failure stays recoverable, through Retry restore or start over. Run Onboarding Again starts a fresh Onboarding run and resets the Guided Tour completely: a running tour ends through its normal restoration, and its checkpoint, snapshot ref, resume affordance, and any restoration-pending notice are discarded; a restoration that still fails is reported with where to reset the layout, never as restored. Settings exposes Run Onboarding Again, Resume Guided Tour (available only while a checkpoint can resume, showing its step), and Replay Guided Tour (labelled Start the Guided Tour over) as three separate entries, separately from Doctor.

Every scene heading receives programmatic focus when that scene settles. Each callout measures its actual target after layout, clamps the callout and pointer to the usable viewport, and remeasures after page change, resize, scaling, localization, panel movement, or target geometry change. A missing or unreachable target pauses with a plain recovery action instead of pointing at empty space or auto-completing. Callouts do not steal focus from the heading or the learner's required control. Protected authentication content is excluded.

Tour motion preserves cause/effect through bounded interruptible pre-cue, travel, arrival, and settle. User action, resize, reversal, Skip, route return, or effective preference change lands in the correct semantic state. Reduced Motion retains sequence, focus, announcements, and action parity through restrained state transitions without long travel. Hidden/collapsed surfaces stop decorative work and duplicate subscriptions. All ten themes, and the selected NieR family (rendered with Basic CSS), receive intentional materials, focus, contrast, and motion. Background interaction is blocked only where it would invalidate the current action. Low-resource or squeezed layouts retain every choice and recover honestly from an unreachable target.

Onboarding acceptance now requires the v2 eleven-stage dependency graph, unchanged six-stage connect shortcut, explicit Project-deferred path, Settings-owner draft preview/rebind/rollback, fenced first-time and existing-source authentication, one idempotent owner commit, postcommit provider/Free Models continuation, no-secret resume and predecessor migration, and exact fourteen-action request/result/return coverage. Static schemas and the named phase/draft-transfer tests establish value consistency only; six-width/ten-theme rendering, native owner dispatch, durability, restart, security, focus/accessibility, motion and full journeys remain unproved. This reconciles the separate September 3 Onboarding owner obligations without claiming that the unchanged concept or native application implements them.

Tour acceptance requires the current Chat -> workspace -> Planning sequence, every manual and Show Me path with shared owner predicates, measured zero provider requests and usage increments, same-answer ELI5 as one extra, simpler reply with the original reply unchanged (DL-126), planning action/dwell shares of at least one half, a real answer edit with visible specific consequence, restore/default versus explicit Keep, safe checkpoint recovery, missing-target and restoration-failure negatives, keyboard/focus/geometry checks, all ten themes, constrained widths, and Reduced Motion. The historical v2 schemas/fixtures and their ten-action/Usage-first/Chat-final/no-resume assertions are superseded migration inputs. The current v3 schema and Final GUI consumer enforce the replacement static obligations and reject those predecessors; passing them cannot establish native/runtime, durable recovery, or visual acceptance. Checkpoint references and revalidation records require real owner implementations before they can be used as runtime evidence.

The recovery projection's `selected_route` records owner-route intent only. Project recovery-side eligibility never supplies effective Forge dispatch availability: Open Repository and Delete Repository remain disabled until the exact Forge currentness, permission, capability, central registration/wiring and handler gates resolve; missing owner proof stays unavailable. Opening an owner details/handoff view does not execute the operation.

### PWIZ-021 - Product Onboarding draft-first state machine and connect-existing shortcut

```yaml
plan_unit_id: PWIZ-021
unit_type: owner_boundary
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Product Onboarding owns the reversible draft-first eleven-stage semantic dependency graph and the unchanged
  six-stage connect-existing shortcut. FO-22, 2026-11-02: After an earlier answer is replaced or given up, Back visits
  only steps that remain valid for the current choices and preserves still-valid answers; going forward cannot silently
  reinstate the abandoned branch, its source or its authorization. Back from a fresh Review after a permitted discarded
  attempt returns to the still-valid step before that attempt, never to an empty Creating screen or an implicit retry.
  Existing Project/Forge recovery prerequisites and known-remote-effect fences still decide whether an attempt may be
  discarded; Back neither undoes nor repeats settled owner work. Before the context-specific reviewed commit, only bounded read-only preflight
  and individually consented selected-source authentication may run. Project System commits the selected existing owner
  command and required child receipts once, including Settings-owned exact-ID copy/rebind and readback, before broad
  provider setup. The actual committed Project then enters provider_setup, optional free_models_setup and truthful Ready.
  Explicit Project deferral offers provider_setup and optional free_models_setup on the named Computer under application scope without inventing a Project. UI choreography remains fourteen
  typed local actions (ui.onboarding.choose_look added by DL-153), never an Onboarding backend or command family. Each
  ui.onboarding.choose_look request replaces only the fields it sets in the session''s optional look_choice; absent or
  null fields mean nothing chosen yet. A resumed setup repaints that stored look choice, NieR Mode included, and null
  fields fall back to F3-520''s start rule; this session choice performs no Settings write before commit. The 2026-10-14
  presentation updates consume FinalGUISpec F3-655 (Planning Wizard theme matching) and F3-656 (onboarding art and the
  chosen look through Create Project), with no new local action or commit authority. Amended 2026-10-17 (DL-228): the
  onboarding concept''s owner table marks eight command ids as not canonical; none is catalogued, and onboarding ships
  none of them. Each routes as follows until its owner admits an id: restoring a backup (cmd.restore.apply in the concept)
  dispatches the Backup owner''s existing cmd.restore.server_full or cmd.restore.project_as_new by the chosen scope,
  after cmd.restore.preview; installing a tool product (cmd.tool_product.install) is the Installer owner''s cmd.installation.install;
  detecting installed provider tools (cmd.integration.connection.detect) is cmd.tool.discover; probing a device (cmd.ssh_connection.device.probe)
  and checking a network share (cmd.storage.share.mount_check) are the selected source''s cmd.project.source_location.test;
  installing an SSH key (cmd.ssh_connection.key.install) is the Server owner''s cmd.server.ssh.public_key.install (SRV-018),
  and making a new one is cmd.server.ssh.key.create (SRV-019); enabling a free-model route is the Models owner''s
  cmd.free_models.route.enable (MS-222); and discovering an SSH key (cmd.ssh_connection.keys.discover) is the Server
  owner''s cmd.server.ssh.keys.discover (SRV-020). Amended 2026-10-29
  (O1–O12; PM7): Onboarding presentation is F3-663’s one Pip with family worlds, bounded shared physics/solved strings
  with implementation technique open (O2 A, Jared 2026-10-30) and optional live voice/music; its former no-physics/no-loop
  presentation prohibition is superseded. Preserve every stage graph, commit/recovery boundary and the fourteen ui.onboarding
  actions. Bubble is decorative aria-hidden; option question note is the single shared option-help note (DL-260). O12
  B (Jared 2026-10-30): Creating Continue/Ready require both completed owner phases and the last block landing; Reduced
  Motion settles instantly, and no landing claims owner work completed. O6, Jared 2026-10-30: look-tile hover is silent
  and changes no theme; click or keyboard activation changes the look through the existing typed local action and persistence
  boundary. O1–O12/O7, DL-260 source-boundary clarification: stage, family worlds, scene/voice, tips and error reactions
  consume the one Pip, sound and option-note owners. Choice explanations use the existing typed local action; post-commit
  owner interactions require the actual committed Project. O10/O12, PM7 Step4 final-source alignment, 2026-10-30 (integration
  e9b15abc64): Ready’s existing ui.onboarding.finish tour intent visibly lifts the shared Pip and its connected line
  before the unchanged Tour opens. One current handoff guard rejects a second press and settles exactly once, without
  an extra owner action (DL-260). Reduced Motion finishes the handoff instantly. Creating remains gated by current owner
  completion and the last block landing; touchdown audio is F3-599’s shared cue and is never completion evidence. QA
  round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Q6/Q7: point to the actual backup before asking to unlock it. A
  Recovery Kit is an untrusted locator plus protected recovery credential, not a storage place, backup payload, NAS password
  or cloud sign-in. Offer the Kit first, then the explicit no-Kit path to a folder, another device/NAS, or a cloud service.
  Continue waits for the selected file/folder/device/account and required fields. Validate the locator/trust and reach/authenticate
  the selected place through its existing owner. An accepted Kit may unlock that backup, but cannot bypass storage authentication.
  Show Unlock the backup only for a still-locked backup without an accepted unlock; name its selected place. Select a
  copy, coverage and preview only afterwards. Repointing invalidates the former unlock and snapshot selection. Owner
  recovery prerequisites, approval, protected secret handling and actual restore/Project commit boundaries remain mandatory;
  only a verified Backup owner result proves unlock or restore. QA2 follow-up N1, integration 6609384fd0; DL-258: A reached
  backup place is bound to the selected service or device, not a reusable signed-in/ready boolean. Choosing another source,
  service, device, Kit or folder invalidates its old reach proof, protected access fields, unlock, copy selection and
  completed bucket check. A late sign-in/check result stays bound to the service/device it authenticated and cannot advance
  a different current choice. DL-259, Jared 2026-10-31: D1 A: the online-service step creates or selects a code repository;
  onboarding does not publish a website, GitHub Pages, GitLab Pages or another site. Local-only Project choices remain
  valid. D2 A: explicit always-on Server setup on this computer, manual private HTTPS, a self-hosted Remote Link gateway,
  rarer SSH key types, China-region AI variants and local AI servers live in Settings, with a clear context-correct pointer
  from onboarding. The ordinary This computer choice remains the easy local-work default. The wizard says AI accounts
  available in this setup, not every AI. Existing Settings routes and owners retain the advanced capabilities. D4: confirm
  provider admission and executable conformance immediately before building Puppet Master. The wizard lists its provider
  choices without unconfirmed/not-verified badges, warnings or caveats. This scheduling decision does not change per-account
  authentication, entitlement, health or quota truth: Ready is the shared account owner’s current usable result, not
  merely signed in. D6 A: the human signs in on the initiating active device while the AI/tool runs on the selected execution
  host. Official tool sign-ins and private account roots stay with that tool on that host; direct API keys are held by
  Puppet Master’s secure credential store on that host. Onboarding, Settings, model selection and Usage share stable
  account/profile/host/environment references, never provider-name booleans or copied secrets. Protected returns are
  bound to the exact operation, initiating Client/session/generation and execution host. Changing account, host or route
  invalidates stale validation; another account of the same provider has a distinct identity. Audit FF-01..12: Review
  binds the exact provider/instance/account and repository or creation target. GitHub Internal requires an eligible enterprise
  organization capability; personal repositories cannot be Internal. GitLab uses the exact personal/group/subgroup namespace
  and instance visibility policy. Bitbucket Cloud binds an authorized workspace and explicit chosen/default Project with
  visibility compatibility; Data Center resolves an actual project key, including a supported personal Project. Azure
  Services binds organization and team Project; Server binds collection URI and team Project; selecting an existing repository
  carries its owner-resolved Project identity. Forgejo/Gitea use Public/Private repository privacy, not a fabricated
  Internal value; Forgejo and Gitea are self-managed only (DL-273). Each requires a real instance profile (DL-273). Provider/owner
  changes invalidate incompatible visibility/container/auth choices; current provider-specific naming and Git ref validation
  precede availability. The selected actual auth method and least-privilege scopes must match the saved instance profile.
  Review shows privacy, target/instance, branch and material creation consequences, with expandable exact details and
  owner-routed Edit links. DL-259, Jared 2026-10-31, D4/D6: cursor_sdk is the separate Cursor SDK direct-provider entry,
  with API key as its default auth surface. A user key bills that user’s plan and a service-account key its owning team;
  these remain distinct account/billing identities. cursor_cli keeps browser login as its default and an advanced optional
  CLI-key path; it does not rename or absorb the SDK entry. alibaba_token_plan is a separate direct-provider entry for
  Alibaba Token Plan, a monthly-credit subscription with its own key and Singapore route identity, distinct from Alibaba
  Coding Plan and DashScope pay-as-you-go. MiniMax M Plan is the current label, with MiniMax Coding Plan retained as
  a former-name/search alias; OpenCode Console replaces the Zen display name and is a pay-as-you-go gateway. A label
  change never changes a saved provider/account ID. DL-259 P18/D5: any currently usable free route contributes to the
  same AI readiness summary as a usable paid route. A free-only setup can be Ready; catalog presence or sign-in alone
  still cannot prove usability. DL-259 srv final, 2026-10-31: what the person actually set up is what the app shows.
  Enter/finish binds the shell, Settings and status views to the stable Client, Server, Execution Host, route and Project
  identities supplied by current owner results and registries, with their actual readiness/deferred state. Display names
  never become IDs, and the reviewed setup plan is intent rather than effective state. Onboarding creates no second account/server/Project
  registry or durable handoff writer; its initial context is a non-authoritative join of existing owner receipts/projections,
  followed by their normal updates. No concept-global object, event or store key is a product contract. DL-259 P10 /
  QA2 M7, 2026-10-31: retain the provider category the person chose under No account yet when returning to AI setup,
  and present that category’s providers first. This is reversible local navigation/draft state, not a persisted preference,
  account connection, provider readiness result or owner mutation. DL-259 late integration, 2026-10-31: pressing the
  AI phase’s Skip for now immediately acknowledges the skipped choice and brings its concise skipped-state/consequence
  message into view at the start of that step, rather than leaving the feedback below a long provider list. It does not
  wait for detection, sign-in or key checks. Optional Free Models remains available and continuation reflects the explicit
  phase skip. No account becomes Ready from skipping; current paid/free account usability still comes from its owner.
  This phase skip remains distinct from whole-session Skip. Reduced Motion reveals the feedback in its settled position.
  DL-259 FO-4, 2026-10-31: onboarding provider rows and connected-account summaries show the category and concise product/account
  identity without billing explanations, prices, limits or extra-usage pitches. Retain useful category names and exact
  account/product distinctions; this presentation rule does not alter the provider owner’s charging model, auth surface,
  account identity or credential custody. DL-259 FO-9 final, 2026-10-31: Creating’s checklist and block stack share the
  accepted owner’s phase/effect projection. When GitHub creation only partly settles, show only verified completed phases
  as checked or landed blocks; the phase proven to have failed may show failure and unexecuted/unproven phases remain
  pending. Unexecuted or unproven phases stay pending through an incomplete or unclear result until a later accepted
  owner result from Continue Setup or Check again proves those effects settled. The checklist, stage block count and
  stage progress use that same result; a settled phase keeps its block and an unproven phase has no completed block.
  Refresh alone neither completes a phase nor repeats a settled remote create. Transport completion and animation never
  prove the later registration, settings or connection steps. The recovery banner/actions, Continue availability and
  Ready use that same current owner result; O12’s last-block landing condition is additional to owner completion, never
  a replacement for it. DL-271 FO-11, 2026-10-31: where an OpenCode server requires its own HTTP Basic credentials, the
  Password field asks for that server’s password, not an AI provider’s API key or the person’s Puppet Master sign-in.
  Its hint states that distinction and identifies credential custody in the OS keychain on the selected execution host,
  through the existing credential owner. Optional server auth stays optional when the server needs none. Protected entry,
  secret-free readback and exact host/account binding remain; an API-key-only hint is used only on an actual API-key
  field.


  DL-272 RV-1/RV-17 and Free Models, 2026-11-01: Project-bound provider setup remains post-Project-commit; N15 Later uses explicit application/Computer scope. Existing Ready accounts
  stay usable while another account/key is added; Cancel removes only that addition. MA-045/046 own protected fallback
  pages, credential-specific labels and execution-host custody. MS-121 owns waiting/cancellable Free Models sign-in and
  the exact route Turn off action; MS-122 keeps Almost ready when no paid or free route is usable. No new ordinary setting
  or credentials inside the wrapper.


  DL-272 RV-3: in connect-existing only, an explicit native-Client Tailscale/Headscale Sign in may precede the Server
  list through the existing auth owner. This narrow human-authorized exception does not admit provider setup, Project
  writes, endpoint mutation or PM trust before their existing commit/Review boundaries.


  DL-273, Jared 2026-11-01: hosted Forgejo is not offered. Forgejo exposes only forgejo_self_managed and requires the
  person’s actual server address; Gitea also exposes only its self-managed variant (DL-273). A retired hosted variant
  value is not a valid current instance, adapter or setup-plan profile and grants no account, repository or connection
  authority. Returning to a self-managed choice still requires its explicit address and current owner verification. Jared
  left repository-restricted Forgejo tokens for now; existing account-based identification, authentication and repository
  selection remain unchanged, with no new restricted-token support admitted.


  DL-273, Jared 2026-11-01: Consume the Forge owner’s narrowed provider admission. Forgejo and Gitea are self-managed
  only; Cursor Origin source control and its native/mirror profiles and inspector are retired. Cursor AI is unchanged.
  generic_git and generic_host remain transport-only, never aliases that restore retired provider, review, CI, auth or
  mirror authority.
  PWIZ-037 consumes the same Project-owned setup draft from New Project and conversion-to-new. Your usual settings means the resolved ladder, while a selected Project supplies its own changes, selected owner things and chosen account IDs through SSYS-036/062 and MA-074. Project deferral carries no commit proof and offers AI setup before No project landing. The first-run look uses Settings resolved first-paint authority, retaining Basic Dark only for the bundled fallback or pre-claim ephemeral case; existing explicit values are never overwritten.'
gui_related: true
gui_classification_reason: Defines the complete visible first-run flow, branching, copy density, actions, and state presentation.
depends_on:
- SIR-003
- PSB-001
- SRV-001
- SRV-004
- RAS-001
- BRS-001
- PJCT-001
- SCS-011
- SSYS-007
- SSYS-036
- PJCT-007
- PJCT-008
- MACS-005
- MS-122
- SP-231
unblocks: []
acceptance_criteria:
- The eleven exact ordered stage IDs consume product_onboarding_contracts.schema.json main_stage_order; Final GUI uses
  the same definitions. These are dependencies, not eleven forced equally complex screens.
- After a verified remote create with later local failure, automatic_preparation observes the retained Project recovery
  result under the PJCT-007 generic composition — the exact GitHub case via PJCT-008, other provider routes open — and
  presents Continue Setup, Open Repository, and Delete Repository as owner-route projections; no new local action mutates,
  and no silent re-create or silent delete occurs.
- Continue Setup is enabled only with the explicit Project-owned recovery/resume transition and owner-resolved typed
  join, contracted as cmd.project.resume_creation with a creation_recovery_resume_binding with client booleans never
  granting authority, and is otherwise visible but unavailable until current draft, permission, recovery claim, central
  registration, wiring, and handler availability all hold for the resume command, or while another attempt holds the
  one-active-resume claim; owner resume eligibility stays distinct from effective dispatch availability and a verified
  created remote alone never forces available=true; replaying the original idempotency key never resumes; Open Repository
  uses the verified binding through the real Forge open-in-browser command; Delete Repository is separate explicit destructive
  intent consumed from the Forge FGI-021 delete admission with its exact currentness and target-bound confirmation, never
  automatic, never Project-local, and unavailable while the remote effect is unknown.
- Connect-existing retains the exact six-stage shortcut, omits hidden Project/provider work, and claims Ready only from
  its reviewed usable owner route.
- The guided deferred-project path has no Project identity or commit binding; actual application-scope AI/account results may establish readiness on the named Computer, and unverified state remains pending.
- Before commit, selections, Project metadata/folder/source browsing, bounded read-only checks, and Settings draft previews
  leave no Project, destination files, history, repository, clone, sync or Settings mutation.
- Selected-source authentication is just-in-time, separately permission/consent/currentness/Client fenced, owner verified,
  and unrelated to broad AI-provider setup.
- Review shows source, destination, work computer, name, copy summary, privacy, skips and stale checks; Edit retains
  later still-valid choices.
- Create Project, Add Project or Restore Project commits the exact reviewed draft/hash through Project System 3.1, never
  cmd.project.create or cmd.source_control.repository.init.
- Project registration is listed/persisted only after required child-owner results and Settings readback; acknowledgement,
  provisional identity, partial work and cancelled/failed work are not completion.
- Idempotent replay returns the same committed Project and owner results; Project-bound provider_setup requires the exact real Project; N15 Later uses the explicit application binding.
- Detected usable accounts and copied routes appear first and become Ready after current owner verification without Connect/Use
  This Installation/Use This Provider/Open Installer.
- Only selected external vendor CLI paths offer explicit official-source Install on the selected Host; API/SDK/shipped
  dependency paths never invent a provider-CLI Install.
- Free Models is optional inside Onboarding after the paid-provider prompt, including after Skip; underlying account
  records and saved explicit model order remain canonical.
- Every local action preserves exact revision/generation/return context and never claims a production receipt or native
  owner success.
- Back is reversible before commit and cannot uncreate a committed Project; Close/resume preserves draft or unfinished
  provider phase, and optional skip differs from whole-session Skip.
- 'FO-22: After an earlier answer is replaced or given up, Back visits only steps that remain valid for the current choices
  and preserves still-valid answers; going forward cannot silently reinstate the abandoned branch, its source or its authorization.
  The rule still holds after repeated visits that left the earlier answer unchanged before its eventual replacement.'
- 'FO-22: Back from a fresh Review after a permitted discarded attempt returns to the still-valid step before that attempt,
  never to an empty Creating screen or an implicit retry. Existing Project/Forge recovery and remote-effect fences remain authoritative.'
- Help/disclosures are bounded ephemeral typed local actions; source and provider owner commands remain separately typed
  and permission bound.
- Ready starts no Goals, Plans, agents, builds or provider requests; optional Guided Tour follows PWIZ-023.
- 'QA round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Q6/Q7: point to the actual backup before asking to unlock it.
  A Recovery Kit is an untrusted locator plus protected recovery credential, not a storage place, backup payload, NAS
  password or cloud sign-in. Offer the Kit first, then the explicit no-Kit path to a folder, another device/NAS, or a
  cloud service. Continue waits for the selected file/folder/device/account and required fields. Validate the locator/trust
  and reach/authenticate the selected place through its existing owner. An accepted Kit may unlock that backup, but cannot
  bypass storage authentication. Show Unlock the backup only for a still-locked backup without an accepted unlock; name
  its selected place. Select a copy, coverage and preview only afterwards. Repointing invalidates the former unlock and
  snapshot selection. Owner recovery prerequisites, approval, protected secret handling and actual restore/Project commit
  boundaries remain mandatory; only a verified Backup owner result proves unlock or restore.'
- 'QA2 follow-up N1, integration 6609384fd0; DL-258: A reached backup place is bound to the selected service or device,
  not a reusable signed-in/ready boolean. Choosing another source, service, device, Kit or folder invalidates its old
  reach proof, protected access fields, unlock, copy selection and completed bucket check. A late sign-in/check result
  stays bound to the service/device it authenticated and cannot advance a different current choice.'
- 'DL-259, Jared 2026-10-31: D1 A: the online-service step creates or selects a code repository; onboarding does not
  publish a website, GitHub Pages, GitLab Pages or another site. Local-only Project choices remain valid. D2 A: explicit
  always-on Server setup on this computer, manual private HTTPS, a self-hosted Remote Link gateway, rarer SSH key types,
  China-region AI variants and local AI servers live in Settings, with a clear context-correct pointer from onboarding.
  The ordinary This computer choice remains the easy local-work default. The wizard says AI accounts available in this
  setup, not every AI. Existing Settings routes and owners retain the advanced capabilities. D4: confirm provider admission
  and executable conformance immediately before building Puppet Master. The wizard lists its provider choices without
  unconfirmed/not-verified badges, warnings or caveats. This scheduling decision does not change per-account authentication,
  entitlement, health or quota truth: Ready is the shared account owner’s current usable result, not merely signed in.
  D6 A: the human signs in on the initiating active device while the AI/tool runs on the selected execution host. Official
  tool sign-ins and private account roots stay with that tool on that host; direct API keys are held by Puppet Master’s
  secure credential store on that host. Onboarding, Settings, model selection and Usage share stable account/profile/host/environment
  references, never provider-name booleans or copied secrets. Protected returns are bound to the exact operation, initiating
  Client/session/generation and execution host. Changing account, host or route invalidates stale validation; another
  account of the same provider has a distinct identity. Audit FF-01..12: Review binds the exact provider/instance/account
  and repository or creation target. GitHub Internal requires an eligible enterprise organization capability; personal
  repositories cannot be Internal. GitLab uses the exact personal/group/subgroup namespace and instance visibility policy.
  Bitbucket Cloud binds an authorized workspace and explicit chosen/default Project with visibility compatibility; Data
  Center resolves an actual project key, including a supported personal Project. Azure Services binds organization and
  team Project; Server binds collection URI and team Project; selecting an existing repository carries its owner-resolved
  Project identity. Forgejo/Gitea use Public/Private repository privacy, not a fabricated Internal value; Forgejo and
  Gitea are self-managed only (DL-273). Each requires a real instance profile (DL-273). Provider/owner changes invalidate
  incompatible visibility/container/auth choices; current provider-specific naming and Git ref validation precede availability.
  The selected actual auth method and least-privilege scopes must match the saved instance profile. Review shows privacy,
  target/instance, branch and material creation consequences, with expandable exact details and owner-routed Edit links.'
- 'DL-259, Jared 2026-10-31, D4/D6: cursor_sdk is the separate Cursor SDK direct-provider entry, with API key as its
  default auth surface. A user key bills that user’s plan and a service-account key its owning team; these remain distinct
  account/billing identities. cursor_cli keeps browser login as its default and an advanced optional CLI-key path; it
  does not rename or absorb the SDK entry. alibaba_token_plan is a separate direct-provider entry for Alibaba Token Plan,
  a monthly-credit subscription with its own key and Singapore route identity, distinct from Alibaba Coding Plan and
  DashScope pay-as-you-go. MiniMax M Plan is the current label, with MiniMax Coding Plan retained as a former-name/search
  alias; OpenCode Console replaces the Zen display name and is a pay-as-you-go gateway. A label change never changes
  a saved provider/account ID.'
- 'DL-259 P18/D5: any currently usable free route contributes to the same AI readiness summary as a usable paid route.
  A free-only setup can be Ready; catalog presence or sign-in alone still cannot prove usability.'
- 'DL-259 srv final, 2026-10-31: what the person actually set up is what the app shows. Enter/finish binds the shell,
  Settings and status views to the stable Client, Server, Execution Host, route and Project identities supplied by current
  owner results and registries, with their actual readiness/deferred state. Display names never become IDs, and the reviewed
  setup plan is intent rather than effective state. Onboarding creates no second account/server/Project registry or durable
  handoff writer; its initial context is a non-authoritative join of existing owner receipts/projections, followed by
  their normal updates. No concept-global object, event or store key is a product contract.'
- 'DL-259 P10 / QA2 M7, 2026-10-31: retain the provider category the person chose under No account yet when returning
  to AI setup, and present that category’s providers first. This is reversible local navigation/draft state, not a persisted
  preference, account connection, provider readiness result or owner mutation.'
- 'DL-259 late integration, 2026-10-31: pressing the AI phase’s Skip for now immediately acknowledges the skipped choice
  and brings its concise skipped-state/consequence message into view at the start of that step, rather than leaving the
  feedback below a long provider list. It does not wait for detection, sign-in or key checks. Optional Free Models remains
  available and continuation reflects the explicit phase skip. No account becomes Ready from skipping; current paid/free
  account usability still comes from its owner. This phase skip remains distinct from whole-session Skip. Reduced Motion
  reveals the feedback in its settled position.'
- 'DL-259 FO-4, 2026-10-31: onboarding provider rows and connected-account summaries show the category and concise product/account
  identity without billing explanations, prices, limits or extra-usage pitches. Retain useful category names and exact
  account/product distinctions; this presentation rule does not alter the provider owner’s charging model, auth surface,
  account identity or credential custody. DL-259 FO-9 final, 2026-10-31: Creating’s checklist and block stack share the
  accepted owner’s phase/effect projection. When GitHub creation only partly settles, show only verified completed phases
  as checked or landed blocks; the phase proven to have failed may show failure and unexecuted/unproven phases remain
  pending. Unexecuted or unproven phases stay pending through an incomplete or unclear result until a later accepted
  owner result from Continue Setup or Check again proves those effects settled. The checklist, stage block count and
  stage progress use that same result; a settled phase keeps its block and an unproven phase has no completed block.
  Refresh alone neither completes a phase nor repeats a settled remote create. Transport completion and animation never
  prove the later registration, settings or connection steps. The recovery banner/actions, Continue availability and
  Ready use that same current owner result; O12’s last-block landing condition is additional to owner completion, never
  a replacement for it.'
- 'DL-271 FO-11, 2026-10-31: where an OpenCode server requires its own HTTP Basic credentials, the Password field asks
  for that server’s password, not an AI provider’s API key or the person’s Puppet Master sign-in. Its hint states that
  distinction and identifies credential custody in the OS keychain on the selected execution host, through the existing
  credential owner. Optional server auth stays optional when the server needs none. Protected entry, secret-free readback
  and exact host/account binding remain; an API-key-only hint is used only on an actual API-key field.'
- 'DL-272 RV-1/RV-17 and Free Models, 2026-11-01: Project-bound provider setup remains post-Project-commit; N15 Later uses explicit application/Computer scope. Existing Ready accounts
  stay usable while another account/key is added; Cancel removes only that addition. MA-045/046 own protected fallback
  pages, credential-specific labels and execution-host custody. MS-121 owns waiting/cancellable Free Models sign-in and
  the exact route Turn off action; MS-122 keeps Almost ready when no paid or free route is usable. No new ordinary setting
  or credentials inside the wrapper.'
- 'DL-272 RV-3: in connect-existing only, an explicit native-Client Tailscale/Headscale Sign in may precede the Server
  list through the existing auth owner. This narrow human-authorized exception does not admit provider setup, Project
  writes, endpoint mutation or PM trust before their existing commit/Review boundaries.'
- 'DL-273, Jared 2026-11-01: hosted Forgejo is not offered. Forgejo exposes only forgejo_self_managed and requires the
  person’s actual server address; Gitea also exposes only its self-managed variant (DL-273). A retired hosted variant
  value is not a valid current instance, adapter or setup-plan profile and grants no account, repository or connection
  authority. Returning to a self-managed choice still requires its explicit address and current owner verification. Jared
  left repository-restricted Forgejo tokens for now; existing account-based identification, authentication and repository
  selection remain unchanged, with no new restricted-token support admitted.'
- 'DL-273, Jared 2026-11-01: Consume the Forge owner’s narrowed provider admission. Forgejo and Gitea are self-managed
  only; Cursor Origin source control and its native/mirror profiles and inspector are retired. Cursor AI is unchanged.
  generic_git and generic_host remain transport-only, never aliases that restore retired provider, review, CI, auth or
  mirror authority.'
- The storage rows whose owner_doc names this unit are materialized here in the form SP-231 sets, and each of these rows passes SP-231's checks for a single row.
validation_surfaces:
- Plans/product_onboarding_contracts.schema.json
- Plans/product_onboarding_contract_fixtures.json
- tests/test_pm_onboarding_phases.py
- tests/test_pm_settings_draft_transfer.py
- future native owner-routing, restart, accessibility and visual/motion receipts; not_run
risk_class: onboarding_parallel_owner_or_overloaded_first_run
reasoning_tier: high
context_scope: product_onboarding_owner_and_flow
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/product_onboarding_contracts.schema.json
node_compile_hint:
  mode: product_onboarding_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_report:register-settings-onboarding.md#1E
- source_report:register-fullthread.md#R-063
- source_packet:PM_Onboarding_Tour_Newbie_First_Addendum_2026-09-03/01_CANONICAL_NEWBIE_FLOW.md
- source_packet:PM_Onboarding_Tour_Newbie_First_Addendum_2026-09-03/02_PROJECT_DRAFT_COPY_AND_COMMIT.md
- source_packet:PM_Onboarding_Tour_Newbie_First_Addendum_2026-09-03/03_SIMPLE_PROVIDER_SETUP_AFTER_PROJECT.md
- source_packet:PM_Onboarding_Doctor_Newbie_First_Complete_Handoff_2026-09-03/01_COMBINED_HANDOFF.md:103-124
- source_packet:PM_Onboarding_Doctor_Newbie_First_Complete_Handoff_2026-09-03/10_ACCEPTANCE_FAILURE_AND_USABILITY_MATRIX.md:81-83
- source_report:reports/concept-packet-integration-20260926/project-recovery-owner.md
- source_report:reports/packet-integration-completion-20260926/project-recovery.md
- /mnt/Cursor/share/puppet-master/2026-10-13-wizard-orch-theme/NOTES.md, SHA-256 ca7f206e6b92440d26972e4eb4113348722fb45245ba8429dad46633b56b49b8
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-13-onboarding-art-glass/README.md, SHA-256 ce5e5e90df41f180e54b89e4fb3fe0087164039728a902aa481cbcc3adacb088
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build-decisions/README.md — Jared's answers (2026-10-30)
- 'DL-260 implementation lineage only: O55.pipStage/pipWorlds/pipScenes/pipVoice, O55.tips, O55.pipOops, pm7ob-explainer,
  handOff(), O55.finish and handingOff are source spellings, not product APIs. /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build/lanes/COVERAGE-AUDIT-astra.md
  D1.'
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build/lanes/onb/REPORT.md — GLM Name/Kept in amendment at 7aafb35322;
  product behavior only.
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build/lanes/fields/REPORT.md — GLM online-service validation and
  same-kind sweep; source implementation serviceChoice and address map are lineage only.
- Concepts/onboarding/opus-5.5/src/js/73-screens-ai.js at cf0ae92b9a; 638b68f169 makes phase-skip feedback immediately
  visible. Source DOM keys, callback helpers and demonstration controls are not product APIs.
- PM7 final-onb FO-4/FO-9; source 73-screens-ai/copy and b75da99bef shownPhases; WIP helper names are source lineage
  only.
- 'PM7 FO-9 final 503368802df57c9d35660d0a89dea15df01afc53 (completes b75da99bef), merged GUI d5a370fc98: 72-screens-review.js
  shownPhases and 55-scenes.js creating props/vars are source lineage, not native API names. Lead 1031175210-c5f1;
  fields report FO-9 final.'
- 'PM7 final batch, lead 1031214952-2d19 (2026-10-31), integration 2819a3def0: FO-11 2a3661f021; FO-12/Unlock 4c6305553d;
  weak-key/waiting view dfbaacbad7. Provider/onboarding/server reports are source lineage only; no concept host,
  seeded situation, artificial delay or helper API is a product requirement. Lead 1031215509-a74e confirms unconditional
  weak-key refusal.'
- DL-272 footage review; integration 7d2dd568be76874ff8b4d3e82bad3701226d248c; lead BATCH-FOOTAGE-REVIEW.md, 2026-11-01.
  Source spellings are lineage, not product API.
- 'Jared 2026-11-01 via PM7 lead: hosted Forgejo is not offered; Forgejo repository-restricted tokens — we can leave
  it for now. Fields8762cda61a658081878344ddff95f9916c1aa0f0 is source lineage only.'
- DL-273, Jared 2026-11-01 via lead1101190655-f8ab; removal of agent-proposed hosted offerings, Cursor AI unchanged.
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens:
- Continue Setup
- Open Repository
- Delete Repository
negative_constraints:
- Do not create a Project, destination, history, repository, clone/import, Settings apply, sync/backup binding or Project-bound broad provider work before the reviewed Project commit. N15 Later uses a separate explicit application setup commit with null Project and creates none of those Project effects.
- Do not treat selected-source auth consent as broad provider, repository or Project authority.
- Do not fabricate Project/account/profile/installation identities or copy secrets.
- Do not add an Onboarding engine, command family, wrapper command, second Settings copy catalog or Free Models credential
  model.
- Do not restore provider-first/four/five/seven/nine-stage predecessors as current producers.
- Do not synthesize readiness or progress from time, cache or UI state.
- Do not turn the modal into a full-page route or nested-modal manager.
- Do not claim native/runtime, recovery, security, visual or motion proof from static fixtures.
stale_retired_dispositions:
- 'Amended 2026-10-11 (Jared 2026-10-10 reseal item 2, DL-153): Resumed Product Onboarding repaints its stored look choice,
  including NieR Mode.'
```
### PWIZ-022 - Product Onboarding motion, accessibility, and migration

```yaml
plan_unit_id: PWIZ-022
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Product Onboarding uses one bounded modal window over the visibly preserved live application, bounded
  interruptible Slint-portable motion, deterministic Reduced Motion and low-resource equivalents, exact path-correct
  progress and keyboard/focus/Back/Close/Escape semantics, no-secret revisioned persistence, and receipt-backed migration
  from legacy provider-first, five-stage, seven-stage and predecessor nine-stage records without fabricating review or
  replaying owner mutations; already committed rows resume only after real Project-owner revalidation; it never becomes
  a full-page route or nested-modal owner branch. A first_run window uses the Settings-resolved first-frame look, with Basic Dark only as bundled fallback or pre-claim ephemeral state; settings_rerun keeps the resolved look on screen. Both preselect that value without a second appearance writer; its wake, act card and
  curtain call take five styles, NieR''s whenever the NieR family is selected and otherwise the painted family''s own
  (F3-600), sharing one trigger, end state, snap and sound path and never holding input. FinalGUISpec F3-656 owns connected
  onboarding art and F3-652 the shared Glass material; F3-654 supplies the settled contrast interpretation. These consume
  the same semantic stages and Reduced Motion boundary. Amended Q22, Jared 2026-10-30 (DL-257): the fifth NieR family
  supersedes independent-override wording; SSYS-043 owns migration and retained Adjust controls. QA round 2, Jared 2026-10-30;
  DL-258; GUI 7d586bad18: Q7/H2/H8: a selected choice’s follow-up belongs immediately in a tray joined to that card,
  before sibling alternatives. One shared joined-choice component owns the join, indentation and line from the parent
  mark across all twelve affected screens (DL-258; source mechanics stay lineage under DL-260). The parent opens into
  the tray in every look, with matching edges, no gap or overlapping lower corner/ring; narrow layouts put the parent
  question note first inside the tray. Arrow keys stay in their own choice list, and the option, its radio and question
  control never overlap. Apply to backup places/Kit, existing-work origins, work computer checks, sign-up links, Settings
  copy, remote route and proxy-configuration choices (certificate choices removed by CERT-1 / srv C1), online service
  kind/address, device notes and connection routes. Naming and Review display the same selected mounted/network source,
  rather than an empty local-location field. Q3/Q8/Q9: question controls answer pointer hover and keyboard focus in the
  current look. Remove duplicate explanation-only disclosures (What is a Server?, the Connect proxy explanation, and
  What does Puppet Master read? on Choose a key); put their information in the shared option tips. Keep functional sections:
  More about keeping versions contains FileSafe, Which proxy contains the Caddy/NGINX/Traefik selector; identity fingerprints
  and Creating/restore receipts are data and remain. H3: SMB sign-in uses the operating system’s shared-folder keychain;
  Puppet Master stores no password. The SSH add-key password remains a separate one-use protected flow; never reuse its
  never-saved hint for SMB. Q4/Q10: there is one progress string. Chapter beads sit on and follow that string’s sag,
  with chapter names below Pip’s feet; Pip replaces the current bead and the current bead occupies no extra width. A
  highlight surrounds the name without covering Pip. The speech tail is cut from the bubble’s own fill/border as one
  silhouette, never a separate visible diamond; NieR keeps its no-tail treatment. H5: the onboarding owner holds one
  original inert-state basis for the entire open lifetime. Replacing an already-open screen acquires only newly encountered
  background nodes; it never re-snapshots nodes already held by that modal as originally inert. Every close/finish/skip
  path removes only the modal’s own holds, preserves pre-existing inert nodes and restores focus/input. Q1/Q2: onboarding
  sound defaults on under general.interaction.sound-effects, through the existing one player and trusted-gesture gate.
  Until the Settings owner supplies the applicable sound preference, retain the factory-on or current effective choice
  rather than muting on every refresh. An explicit readable Project value wins when it binds; a genuinely refused bound
  write remains refused. An unavailable Settings projection never fabricates a saved value or authorizes a write. DL-259,
  Jared 2026-10-31: ELI5: the wizard bar and Guided Tour bar expose the same global general.interaction.mode through
  the Settings owner, with values ELI5 and Expert, labels Plain English and Expert, and default ELI5. Both bars reflect
  the same effective state. Every opened onboarding question tip and prose help section has useful Plain English and
  technical versions, including FileSafe, service differences, storage, remote access and AI/auth choices, assuming no
  coding experience. Screen copy, control labels, exact fingerprints, paths and receipt data stay single; dual copy is
  limited to tips/help (DL-126). A mode change updates an open tip without rewriting a chat reply. Existing cmd.settings.transaction.preview/apply
  owns the preference; ui.guided_tour.toggle_eli5 is a compatibility local adapter to that shared preference, not a tour-only
  setting or chat ELI5 command. The predecessor tour_narration_only tag is retired. D8 A: onboarding has one FileSafe
  switch, default on, covering command blocklist, write scope, security filter and pre-write safe points together. Individual
  controls remain in Settings. The switch expresses a requested owner configuration, never approval to bypass a required
  guard, an absent allowlist/baseline, failed canonical-path resolution, failed initialization or failed safe-point persistence.
  Mandatory policy and effective guard state win; a refused change stays refused with a clear reason. No failure silently
  turns a guard off. DL-259 P10 / QA2 M7, 2026-10-31: retain the provider category the person chose under No account
  yet when returning to AI setup, and present that category’s providers first. This is reversible local navigation/draft
  state, not a persisted preference, account connection, provider readiness result or owner mutation. DL-259 FO-6, 2026-10-31:
  a protected field keeps its typed value through redraws of the same screen and field identity, including typing in
  another field, opening help and changing Plain English/Expert. A blank rendering template alone must not erase it.
  The action clears the field when it consumes the input; leaving/recreating the screen, changing its service/method/target
  or explicit cancel/reset clears it too. Keep that input only in the protected entry control until consumption, never
  in ordinary draft/session persistence, receipts or logs. A filled/masked flag is not a credential or validation proof;
  submission reads the current protected value and rechecks its existing owner requirements.


  DL-272 T03-LOCAL-WORK, 2026-11-01: The This computer tip says where Puppet Master performs the work and keeps local
  Project/history/runs. AI providers, the online copy and backup destinations remain separate choices; it must not promise
  that all data and services stay on this computer.


  DL-272 T05-GITHUB-REACH, 2026-11-01: The GitHub access tip distinguishes the chosen Project on which Puppet Master
  operates from the actual grant or token reach. It must not turn a broad approved grant into a false one-Project access
  promise. Only tips/help have Plain English and technical versions.


  DL-272 FO-16, 2026-11-01: Choosing another option in the same choice ends the previous option’s refusal
  feedback and lets Pip use the new option’s own line, without a cheer. The rejected option remains
  unavailable for its original reason; choosing something else neither repairs nor authorizes it. The current
  selection still receives its own validation and refusal, if any.


  DL-272 FO-19, 2026-11-01: Long values wrap within their detail pane without clipping or a horizontal reading
  scroll. A fingerprint can break after its algorithm label so the hash stays whole on its own line. Display
  wrapping preserves the exact value compared, confirmed or copied. Initial and changed-fingerprint screens
  use the same rule in every look; identity comparison and explicit trust confirmation remain required.
  The applicable stage graph for the explicit Later route includes scoped AI and optional Free Models setup followed by a No project landing. Planning Wizard, PRD Builder and Orchestrator remain Project-required; Goal, Crew, Plan/Deep Plan and scheduled messages/tasks are available in application scope through their owners. No tour step or local action fabricates a Project, commit receipt or native completion.'
gui_related: true
gui_classification_reason: Defines user-visible motion, responsive layout, focus, copy, error, resume, and migration
  behavior.
depends_on:
- PWIZ-021
unblocks: []
acceptance_criteria:
- The setup flow remains one bounded modal with explicit outer margin, modal chrome, an input-blocking scrim that also
  inerts late-mounted body siblings, exactly one dialog accessibility surface named by the active stage or branch, an
  inert/ID-clean outgoing visual layer, focus containment, and exact initiating-control return (or verified active-application-tab
  return for automatic first-run open) across desktop, narrow, and short windows.
- 'Progress and accessibility announcements use the exact active path denominator: the current eleven-stage semantic
  graph, its explicit Project-deferred variant, and six-stage connect-existing shortcut.'
- Close dismisses without completion, Skip records an explicit skipped session, Defer persists the exact resumable continuation
  before dismissal, and Details remains an ephemeral same-stage disclosure with no owner command.
- The modal adds no route-history or breadcrumb chrome; typed Back remains local to its bounded stage/branch presentation.
- The approximately `1.2-1.5 second` hero, `420-560 ms` step transitions, `60-80 ms` choreography stagger, `120-220 ms`
  microinteractions, approximately `700 ms` success settle, same-frame acknowledgement, interruption, reversal, resize,
  theme-switch, Retro stepped treatment, and reduced-motion settle are deterministic; the modal entrance keeps its layout
  bounds fixed and uses opacity/clipping so cross-family theme changes cannot push it outside the required outer margin.
- Focus and screen-reader output follow semantic stage state and never background refresh order; the modal releases inertness
  before Guided Tour starts, and a failed Tour start restores the transferred application focus target without claiming
  a successful handoff.
- Legacy migration preserves decisions, warnings, and valid owner receipts, maps unresolved work into the nine-/six-stage
  draft, requires an unconfirmed Review Setup Plan, and never reruns owner work.
- The one-time domain migration receipt references the canonical storage migration receipt and reports exact accepted,
  stale, dropped, quarantined, per-stage, and per-path counts without storing secret bytes.
- A first_run window paints the Settings-resolved look from frame one, with Basic Dark only for fallback or pre-claim ephemeral state; settings_rerun keeps that resolved look. Preview dispatches no cmd.theme.* and persists only through the single Settings owner at the explicit admissible level.
- With NieR Mode painted the hero moments are NieR's; otherwise each family plays its own wake, act card and curtain
  call in both its variants; Reduced Motion and low resource show each moment's end state, and a key or a press snaps
  a running moment to it (F3-600, DL-153).
- 'QA round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Backup is located/reached before required protected unlock;
  follow-ups are joined to their parent; explanation-only duplicates are removed while functional sections remain; one
  inert-state basis survives replacement; unreadable Project state does not repeatedly mute the preview.'
- 'DL-259, Jared 2026-10-31: ELI5: the wizard bar and Guided Tour bar expose the same global general.interaction.mode
  through the Settings owner, with values ELI5 and Expert, labels Plain English and Expert, and default ELI5. Both bars
  reflect the same effective state. Every opened onboarding question tip and prose help section has useful Plain English
  and technical versions, including FileSafe, service differences, storage, remote access and AI/auth choices, assuming
  no coding experience. Screen copy, control labels, exact fingerprints, paths and receipt data stay single; dual copy
  is limited to tips/help (DL-126). A mode change updates an open tip without rewriting a chat reply. Existing cmd.settings.transaction.preview/apply
  owns the preference; ui.guided_tour.toggle_eli5 is a compatibility local adapter to that shared preference, not a tour-only
  setting or chat ELI5 command. The predecessor tour_narration_only tag is retired. D8 A: onboarding has one FileSafe
  switch, default on, covering command blocklist, write scope, security filter and pre-write safe points together. Individual
  controls remain in Settings. The switch expresses a requested owner configuration, never approval to bypass a required
  guard, an absent allowlist/baseline, failed canonical-path resolution, failed initialization or failed safe-point persistence.
  Mandatory policy and effective guard state win; a refused change stays refused with a clear reason. No failure silently
  turns a guard off.'
- 'DL-259 P10 / QA2 M7, 2026-10-31: retain the provider category the person chose under No account yet when returning
  to AI setup, and present that category’s providers first. This is reversible local navigation/draft state, not a persisted
  preference, account connection, provider readiness result or owner mutation.'
- 'DL-259 FO-6, 2026-10-31: a protected field keeps its typed value through redraws of the same screen and field identity,
  including typing in another field, opening help and changing Plain English/Expert. A blank rendering template alone
  must not erase it. The action clears the field when it consumes the input; leaving/recreating the screen, changing
  its service/method/target or explicit cancel/reset clears it too. Keep that input only in the protected entry control
  until consumption, never in ordinary draft/session persistence, receipts or logs. A filled/masked flag is not a credential
  or validation proof; submission reads the current protected value and rechecks its existing owner requirements.'
- 'DL-272 T03-LOCAL-WORK, 2026-11-01: The This computer tip says where Puppet Master performs the work and keeps local
  Project/history/runs. AI providers, the online copy and backup destinations remain separate choices; it must not promise
  that all data and services stay on this computer.'
- 'DL-272 T05-GITHUB-REACH, 2026-11-01: The GitHub access tip distinguishes the chosen Project on which Puppet Master
  operates from the actual grant or token reach. It must not turn a broad approved grant into a false one-Project access
  promise. Only tips/help have Plain English and technical versions.'
- 'DL-272 FO-16, 2026-11-01: Choosing another option in the same choice ends the previous option’s refusal feedback
  and lets Pip use the new option’s own line, without a cheer. The rejected option remains unavailable for its original
  reason; choosing something else neither repairs nor authorizes it. The current selection still receives its own
  validation and refusal, if any.'
- 'DL-272 FO-19, 2026-11-01: Long values wrap within their detail pane without clipping or a horizontal reading
  scroll. A fingerprint can break after its algorithm label so the hash stays whole on its own line. Display wrapping
  preserves the exact value compared, confirmed or copied. Initial and changed-fingerprint screens use the same
  rule in every look; identity comparison and explicit trust confirmation remain required.'
validation_surfaces:
- future native six-width visual fixtures
- Reduced Motion traces
- keyboard and screen-reader fixtures
- legacy migration fixtures
- tests/test_pm_onboarding_phases.py
risk_class: onboarding_motion_or_resume_state_loss
reasoning_tier: high
context_scope: onboarding_presentation_and_persistence
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/product_onboarding_contracts.schema.json
node_compile_hint:
  mode: onboarding_presentation_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- source_report:wave3-lane2.md#S0098
- /mnt/Cursor/share/puppet-master/2026-10-13-onboarding-art-glass/README.md, SHA-256 ce5e5e90df41f180e54b89e4fb3fe0087164039728a902aa481cbcc3adacb088
  (approved campaign source lineage; not native implementation evidence)
- 'DL-260 source lineage only: C.cards with its under slot and o55-under/o55-card-parent classes implement the shared
  joined-choice tray; these source APIs/classes are not native product contracts.'
- DL-272 footage review; integration 7d2dd568be76874ff8b4d3e82bad3701226d248c; lead BATCH-FOOTAGE-REVIEW.md, 2026-11-01.
  Source spellings are lineage, not product API.
- PM7 final delta FO-16/FO-18/FO-19; lead mail 1101140232-5344, 2026-11-01; integration 0cf2bf59e4d9048d65f56842c7b8bc75eda9be78.
  Actual 60-ui-core.js, 61-components.js, 74-screens-ready.js and 10-window.css under Concepts/onboarding/opus-5.5/src
  are source lineage only.
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
negative_constraints:
- Do not block input on animation.
- Do not require browser-only effects.
- Do not overwrite saved Project or application layout.
- Do not migrate an unresolved draft directly into confirmed Review or Automatic Preparation; do not replay completed
  Project work when a verified committed row resumes provider setup.
```

### PWIZ-023 - Guided Tour newbie-first real-application practice

```yaml
plan_unit_id: PWIZ-023
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Guided Tour is an optional Onboarding handoff in exact Assistant Chat/Teacher, workspace, Planning Wizard
  order. The learner sends the supplied local question, reads Teacher''s same-conversation answer, and sees it in simple
  words through Explain this reply simply, which adds one extra, simpler reply and leaves the original unchanged (DL-126);
  the callout then points to the quick dot by the message box, which makes later replies simple, and names the ELI5 popup
  behind the wand''s ELI5 row, where the chat''s choice is set (DL-126, ACD-484, F3-581); practises the workspace panels
  of PWIZ-035 and performs a real widget action; then describes the book-club goal, answers a meaningful question, reviews
  the plan, edits an answer, and sees the specific consequence before the approval boundary. Planning is about half of
  meaningful actions and dwell time. Amended 2026-10-17 (DL-230, Jared): the bar is that Planning is about half of the
  tour''s actions and time (it read: at least half); the accepted 20-step tour, Planning at 44 percent of actions and
  49 percent of dwell, meets it. Jared will redo the tour completely once chat is rolled in and the Planning Wizard is
  redesigned, so no other tour work is planned until then. Try it and Show Me share each mounted owner''s handler and
  success predicate. Tour state never grants approval or starts work. ELI5, Pause, Skip, Back, safe-step resume, Settings-owned
  Reduced Motion, measured callouts, and focused headings remain usable. Run Onboarding Again resets the tour completely,
  and Settings offers Resume Guided Tour and Replay Guided Tour as separate entries. Skip restores captured state; Finish
  restores temporary layout by default or keeps it only on explicit selection, then lands on the real Planning Wizard
  with the committed Project selected when one exists, otherwise in No project chat on the named Computer (DL-287). While any restore runs, the application''s own notices about it stay quiet in
  every look and the Tour''s closing note says what was put back (F3-521, DL-153). Both predecessor controllers remain
  source lineage only. Guided example/Teacher presentation is F3-656''s; resume prompts and page notes consume F3-447''s
  under-bell staging. The F3-447 reading interval or interaction elsewhere tucks the prompt into F3-453''s shared inbox;
  this is placement, not a tour timeout, Skip, completion or approval. Continue forwards the original prompt''s own typed
  action: this tour''s ui.guided_tour.resume with the existing pm.guided_tour.action_request.v3 session, checkpoint and
  currentness validation. The separate setup prompt retains PWIZ-021/UCC-106''s ui.onboarding.start and pm.product_onboarding.action_request.v2
  resume context. Removal of either owner prompt removes its own bell entry. No new tour action or approval is added.
  DL-259, Jared 2026-10-31: ELI5: the wizard bar and Guided Tour bar expose the same global general.interaction.mode
  through the Settings owner, with values ELI5 and Expert, labels Plain English and Expert, and default ELI5. Both bars
  reflect the same effective state. Every opened onboarding question tip and prose help section has useful Plain English
  and technical versions, including FileSafe, service differences, storage, remote access and AI/auth choices, assuming
  no coding experience. Screen copy, control labels, exact fingerprints, paths and receipt data stay single; dual copy
  is limited to tips/help (DL-126). A mode change updates an open tip without rewriting a chat reply. Existing cmd.settings.transaction.preview/apply
  owns the preference; ui.guided_tour.toggle_eli5 is a compatibility local adapter to that shared preference, not a tour-only
  setting or chat ELI5 command. The predecessor tour_narration_only tag is retired.'
gui_related: true
gui_classification_reason: Defines the three-chapter practice flow, real-application interactions, motion, controls, callouts, focus, and exit state.
depends_on: [PWIZ-021, ACD-431, ACD-484, SP-251]
unblocks: []
acceptance_criteria:
- The exact chapter order is `chat_teacher`, `workspace`, `planning_wizard`; neither the five-chapter controller nor
  Usage-first/Chat-final v2 is current.
- The top controls place `ELI5` beside `Pause` and `Skip Tour`, and the short opening explains ELI5 and Reduced Motion
  together.
- Reduced Motion uses the effective preference; adjustment routes to Settings and there is no Guided Tour-specific motion
  toggle.
- Chat opens first; the supplied question is sent through the real composer, the deterministic answer streams in the
  same labeled conversation, and Explain this reply simply (`cmd.chat.eli5.explain_reply`) adds one extra, simpler reply
  with the same facts while the original reply stays unchanged (DL-126).
- After that step the callout points to the quick dot (`cmd.chat.eli5.set`, later replies only) and names the ELI5 popup
  behind the wand's ELI5 row; neither rewrites the example answer (DL-126).
- Manual and Show Me practice share the same existing owner action and success predicate for the workspace panel steps
  (PWIZ-035) and a real widget action; choreography never invents success.
- Planning Wizard receives about half of meaningful actions and dwell time (amended 2026-10-17, DL-230; the accepted
  20-step tour meets it; the tour contracts' floor is 40 percent), including goal, outcomes, meaningful answer, why,
  review, answer edit, and the specific shared-access consequence with unaffected outcomes held still.
- Unknown editor access remains unresolved; the tour uses the real Wizard names/modes and ends before approval with no
  work started.
- The deterministic novice reply never silently falls back to a provider, model, token, or AI plan.
- Every scene heading receives programmatic focus, and every callout measures, clamps, and remeasures its actual target
  across resize, scale, localization, movement, and route changes.
- Skip is always available and restores layout, Chat state, and focus; Finish defaults to restoration, accepts Keep only
  by explicit selection, and lands on the real Planning Wizard with a committed Project selected when one exists,
  otherwise in No project chat on the named Computer, without starting work or inventing a practice Project (DL-287).
- While a restore runs, the application's own notices about it (a widget removed, a persona applied from the next turn)
  stay quiet in every look, and the Tour's closing note says what was put back (F3-521, DL-153).
- Close/reload resumes the last safe checkpoint after owner-state revalidation without replaying work; checkpoints carry
  stable refs and never raw chat content, secrets, or transient animation geometry.
- Resume returns to the earliest unsatisfied prerequisite; a checkpoint that cannot be revalidated restores whatever
  of its basis is still resolvable and starts a fresh session with a plain notice instead of a dead-end recovery panel,
  and only a restoration failure offers Retry restore or start over.
- Run Onboarding Again discards the tour checkpoint, snapshot ref, resume affordance, and any restoration-pending notice;
  Settings offers Resume Guided Tour only while a checkpoint can resume, beside Replay Guided Tour and Run Onboarding
  Again.
- Reduced Motion, low-resource, missing-target, squeezed-layout, interruption, process-exit, and replay states are covered.
- 'DL-259, Jared 2026-10-31: ELI5: the wizard bar and Guided Tour bar expose the same global general.interaction.mode
  through the Settings owner, with values ELI5 and Expert, labels Plain English and Expert, and default ELI5. Both bars
  reflect the same effective state. Every opened onboarding question tip and prose help section has useful Plain English
  and technical versions, including FileSafe, service differences, storage, remote access and AI/auth choices, assuming
  no coding experience. Screen copy, control labels, exact fingerprints, paths and receipt data stay single; dual copy
  is limited to tips/help (DL-126). A mode change updates an open tip without rewriting a chat reply. Existing cmd.settings.transaction.preview/apply
  owns the preference; ui.guided_tour.toggle_eli5 is a compatibility local adapter to that shared preference, not a tour-only
  setting or chat ELI5 command. The predecessor tour_narration_only tag is retired.'
validation_surfaces: [Plans/guided_tour_contracts.schema.json, Plans/guided_tour_contract_fixtures.json, real-application action observation, callout geometry, focus, Skip-restore, and completion-layout fixtures]
risk_class: tour_fake_shell_or_layout_loss
reasoning_tier: high
context_scope: guided_tour_newbie_first_real_application
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/guided_tour_contracts.schema.json]
node_compile_hint: {mode: guided_tour_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
- source_report:register-settings-onboarding.md#O-07
- source_report:wave3-lane2.md#S0095
- source_packet:PM_Onboarding_Tour_Newbie_First_Addendum_2026-09-03/04_GUIDED_TOUR_REBUILD.md
- source_packet:PM_Onboarding_Tour_Newbie_First_Addendum_2026-09-03/05_DEMO_SCRIPT_AND_COPY_STANDARD.md
- source_packet:PM_Onboarding_Tour_Newbie_First_Addendum_2026-09-03/06_IMPLEMENTATION_ACCEPTANCE_AND_IMPACTS.md
- /mnt/Cursor/share/puppet-master/2026-10-13-onboarding-art-glass/README.md, SHA-256 ce5e5e90df41f180e54b89e4fb3fe0087164039728a902aa481cbcc3adacb088
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-13-notifications/NOTES.md, SHA-256 f09d2b8856652950762b6580b8ebab43022bdf053272738f52720de25922a895
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-16-plans-pass2/sources/opus-5.5--src--js--19-notify.js, SHA-256
  80f415f7e4ef676748322cdf8ce40ea25b4a0adfa5897d4002e83f2ae327f667 (source lineage; not native certification)
negative_constraints: [Do not restore either predecessor controller., Do not restore ui.guided_tour.restore_layout or ui.guided_tour.keep_layout as separate current actions., Do not build a tooltip carousel or parallel demo., Do not use provider credentials or tokens., Do not fabricate action success., "Do not rewrite, regenerate or replace the example answer for ELI5; the simpler version is one extra reply (DL-126).", Do not add a Guided Tour-specific Reduced Motion toggle., Do not let callouts escape the viewport or point at stale geometry., Do not keep a demonstrated layout without explicit selection., Do not leave a partial composer draft after Skip., Do not expose protected authentication content., Do not promote local page/focus presentation into a domain command or handler., Do not treat fixture completion as runtime certification or approval to begin work.]
stale_retired_dispositions:
  - "Amended 2026-10-09 (DL-180): the move-or-dock-chat step retires; the workspace chapter teaches panels (PWIZ-035)."

preserved_exact_tokens:
- ui.guided_tour.resume
```

## Product Onboarding route-and-review correction addendum - 2026-09-01

PWIZ-024 retains the four semantic source intents and independent placement; DL-259 H2/FF-20 supplies the current New/Existing/Restore grouped presentation. PWIZ-021 now applies the September 3 draft/copy/late-commit and postcommit provider phases; the six-stage connect-existing shortcut, the typed local actions (fourteen since DL-153) and existing owner boundaries remain intact.

### PWIZ-024 - Visible project routes, independent placement, and live reviewed setup draft

```yaml
plan_unit_id: PWIZ-024
unit_type: integration_contract
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Product Onboarding keeps the four First Project intents new/existing_local/existing_online/restore,
  presenting New, Existing and Restore with the selected Existing card’s local/online/device choices joined underneath,
  independently selects Server, Storage and Client, and keeps local Git/Jujutsu Safe History independent from optional
  forge hosting and complementary FileSafe. A durable reversible draft includes the Settings-owned Your usual settings or Start
  like another Project preview. Selected-source read-only browsing/validation and individually consented source-account
  authentication may occur before Review; destination, repository, clone/history, Settings and Project mutations require
  the reviewed owner commit. Broad provider setup follows the actual committed Project. DL-259, Jared 2026-10-31: D1
  A: the online-service step creates or selects a code repository; onboarding does not publish a website, GitHub Pages,
  GitLab Pages or another site. Local-only Project choices remain valid. D2 A: explicit always-on Server setup on this
  computer, manual private HTTPS, a self-hosted Remote Link gateway, rarer SSH key types, China-region AI variants and
  local AI servers live in Settings, with a clear context-correct pointer from onboarding. The ordinary This computer
  choice remains the easy local-work default. The wizard says AI accounts available in this setup, not every AI. Existing
  Settings routes and owners retain the advanced capabilities. Audit FF-01..12: Review binds the exact provider/instance/account
  and repository or creation target. GitHub Internal requires an eligible enterprise organization capability; personal
  repositories cannot be Internal. GitLab uses the exact personal/group/subgroup namespace and instance visibility policy.
  Bitbucket Cloud binds an authorized workspace and explicit chosen/default Project with visibility compatibility; Data
  Center resolves an actual project key, including a supported personal Project. Azure Services binds organization and
  team Project; Server binds collection URI and team Project; selecting an existing repository carries its owner-resolved
  Project identity. Forgejo/Gitea use Public/Private repository privacy, not a fabricated Internal value; Forgejo and
  Gitea are self-managed only (DL-273). Each requires a real instance profile (DL-273). Provider/owner changes invalidate
  incompatible visibility/container/auth choices; current provider-specific naming and Git ref validation precede availability.
  The selected actual auth method and least-privilege scopes must match the saved instance profile. Review shows privacy,
  target/instance, branch and material creation consequences, with expandable exact details and owner-routed Edit links.
  DL-259, Jared 2026-10-31: D2 A: onboarding offers NAS, Google Drive, OneDrive, Amazon S3, Backblaze B2, S3-compatible,
  SFTP and WebDAV backup choices, retaining their exact owner family/profile/locator identity. Azure Blob, Google Cloud
  Storage and REST-server destinations remain available in Settings > Backup & Restore, with a clear pointer. The Backup
  owner still supports all eleven registered families. D2 A: repository object-format selection and its permanence acknowledgement
  belong in Settings, not onboarding. Existing-repository format observation, unknown/capability handling and the Source
  Control owner’s safeguards remain unchanged. DL-259 H8: Naming and Review show the actual resolved NFS, SMB or already-connected
  share/path selected by the source owner, preserving its identity instead of displaying an empty local-only field. DL-259
  late integration, 2026-10-31: for an unnamed Project using the automatic local destination, Name shows the base destination
  plus “in a folder with your Project’s name”. The line inserts the selected Computer’s resolved code.execution.projects-folder destination. Its factory value is execution_host_home_relative Projects, expanded against that actual Host’s home (for example ~/Projects on Unix), never a fixed Documents destination or the initiating Client’s home. A placeholder or unselected suggestion never supplies a chosen folder leaf.
  Typing a name or explicitly choosing a suggestion adds that current draft name; clearing it restores the generic line.
  The local-location picker’s On this computer card names the base destination. Existing folders and selected network/mounted/remote
  sources still display their actual resolved location under H8. These are truthful draft previews and create no folder
  or Project before the reviewed commit. DL-259 late integration, 2026-10-31: a typed online-service address belongs
  to that service and its hosted/self-managed variant. Switching choices retains each choice’s own draft text for return
  and never substitutes another service’s address. An untouched or resumed choice resolves its actual current service,
  default variant and address consistently. Only the selected service/variant/address enters the reviewed setup plan.
  Changing the service, variant or instance invalidates incompatible account, repository, visibility and auth/preflight
  proofs under the existing owners. Remembered address text conveys no authentication or readiness and creates no setting,
  account registry or new durable storage family. DL-259 late integration, 2026-10-31: the online-copy/import service
  screen’s displayed selection, Continue availability/reason and activation consume one current resolved service/variant/address
  validation result. A missing or invalid required address keeps Continue unavailable, and activation rechecks that same
  current choice before any navigation, draft acceptance or owner dispatch; refusal has no partial effect or crash. Untouched
  defaults, Review Edit and resumed choices use that same interpretation. Protect Connect and restore destination Continue
  likewise recheck their displayed owner prerequisites at activation. Existing domain permission, exact identity, generation
  and currentness gates remain authoritative; a visually enabled button alone never authorizes owner work.


  DL-272 RV-12, 2026-11-01: A service’s name-in-use refusal stays bound to that exact service/instance, owner/place and
  name through Details, Review and retry; a redraw or fresh Review cannot call it available. Creating offers Change the
  name and Review again. GitHub may offer Skip the online copy only before any remote effect; these choices create a
  fresh reviewed attempt, never resume authority for a refused effect.


  DL-272 REVIEW-FIRST-MISSING, 2026-11-01: Review leads with the first missing prerequisite and its owner-correct Fix
  action. It cannot lead with Checked above a plan that cannot be committed.


  DL-272 RV-15, 2026-11-01: Source-control Browser didn’t open? names the real authorization or verification page and
  offers Open the page and Copy address with a fresh fenced wait. It clears stale browser-opened feedback without accepting
  an old authorization result.


  DL-272 P74-IMPORT-HISTORY, 2026-11-01: Bringing in a Project preserves its source history. Import does not describe
  the existing Project as newly empty or replace its history with a new initial history.


  DL-272 P74-READY-ONLINE, 2026-11-01: Ready lists the online copy actually created or brought in, from the settled owner
  result. Skipped or failed online work is not listed as completed.


  DL-272 P74-BACK-SELECTION, 2026-11-01: Back within the same service preserves the selected Project while its context
  remains current; a changed service, instance or owner still invalidates incompatible selection and auth proof.


  DL-272 P21-NEW-NAS-FOLDER, 2026-11-01: A Project targeted at a new NAS folder is described as a new, empty folder.
  Creating makes that selected folder through its filesystem/Project owners after confirmation, before publication; browsing,
  naming and Review create nothing.


  DL-272 P63-ACTION-COPY, 2026-11-01: Review’s lead and Creating’s title describe the actual create, add, bring-in or
  restore action; they do not call every journey Create a Project.


  DL-272 GLM1-SERVICE-LEAD, 2026-11-01: The online-service lead asks which website keeps the online copy and works for
  every supported service, rather than naming only GitHub. It promises repository setup, not website publishing.


  DL-272 M8-CHECK-TOKEN, 2026-11-01: The token validation action says Check token and checks the current protected input
  through the existing auth owner. Opening a token form or typing a token does not mark it Ready.


  DL-273, Jared 2026-11-01: hosted Forgejo is not offered. Forgejo exposes only forgejo_self_managed and requires the
  person’s actual server address; Gitea also exposes only its self-managed variant (DL-273). A retired hosted variant
  value is not a valid current instance, adapter or setup-plan profile and grants no account, repository or connection
  authority. Returning to a self-managed choice still requires its explicit address and current owner verification. Jared
  left repository-restricted Forgejo tokens for now; existing account-based identification, authentication and repository
  selection remain unchanged, with no new restricted-token support admitted.


  DL-273, Jared 2026-11-01: Consume the Forge owner’s narrowed provider admission. Forgejo and Gitea are self-managed
  only; Cursor Origin source control and its native/mirror profiles and inspector are retired. Cursor AI is unchanged.
  generic_git and generic_host remain transport-only, never aliases that restore retired provider, review, CI, auth or
  mirror authority.

  DL-273, Jared 2026-11-01: A saved onboarding draft with a retired Source Control service or hosted variant is not relabelled as an admitted provider. Its service, variant, address, account, repository, credential and authorization references and Review confirmation are invalidated. The person explicitly selects an admitted service, address and account before current owner checks and Review can succeed.

  DL-273, Jared 2026-11-01: Before any Source Control service action, the actual effective service and variant
  must pass current Forge-owner admission regardless of whether the choice comes from the main draft, saved
  or uncommitted controls, or an incoming action. An unpicked online-service draft cannot authorize an
  obsolete restored card choice. A retired selection cannot start protected sign-in, discovery, setup or
  other service work; the existing typed disabled or rejected result settles before any owner handoff.

  FO-22, 2026-11-02, DL-273 follow-through: Source-control sign-in, details and repository-list steps require a current
  admitted service selection; Back skips them when that prerequisite has been invalidated. A resumed session whose
  retired Source Control choice invalidates its current sign-in, details or repository-list step opens the service
  chooser; the first Back leaves that chooser for the preceding still-valid step instead of reopening an invalidated
  step or looping. The missing choice is presented as a service to choose again, not a raw empty-value label. Explicit
  admitted selection and fresh owner validation remain required; redirecting supplies no service or authorization.
  PWIZ-037 is the common re-entry presentation. A new registry Project from unregistered folder/online/device content is eligible for detached settings copy; merely opening an existing Project, Later and connect-only are not. Every source route consumes SCS-025 inspection; work Computer and file source remain distinct. P7 preserves spaces in the local folder name. The exact per-service create/link fields use FGI-023 and PJCT-010, Standard backup uses BRS-032, and Jujutsu object-format choice remains only in Settings. Existing PM7 FO-22 current-answer applicability, valid Back history, invalidated abandoned branches, owner-result feedback, service admission and fresh Review behavior remain binding.'
gui_related: true
gui_classification_reason: Defines the visible First Project choices, connect-existing order, editable live Review projection,
  and defer behavior.
depends_on:
- PWIZ-021
- SCS-012
- FGI-011
- RAS-014
unblocks: []
acceptance_criteria:
- 'DL-259 H2/FF-20: the First Project stage shows New, Existing and Restore as three aligned, keyboard-reachable groups.
  Selecting Existing reveals its local/online/device choices in the joined tray before sibling alternatives. The four
  semantic intents new/existing_local/existing_online/restore remain reachable, with no unrelated More/Other Project
  Choices disclosure hiding a route.'
- Open a folder here supports a local folder, an OS-mounted SMB/NFS location, or Advanced SSH transport; Restore a backup
  uses its own backup source and transport and never reuses the ordinary folder path by implication.
- Server (where work runs), Storage (where files live), and Client (the device in hand) remain independent selections;
  mounted, SMB, NFS, and SSH storage choices do not force Server or Client identity.
- Local Safe History explicitly selects Git or Jujutsu without an account; FileSafe is an independent complementary safeguard;
  an online copy is optional and requires a verified forge account plus an explicit repository binding.
- The connect-existing stage first records one of four routes — Local or VPN, Tailscale with hosted or Headscale control,
  Reverse proxy, or Puppet Master Remote Link; bounded read-only discovery may project candidate endpoints before Review,
  while identity verification and pairing by approval, code, or QR remain owner-controlled work after confirmation.
- No visible `I recognize this Puppet Master` checkbox exists; verified Server identity plus the Server-owned pairing/trust
  result is the only recognition boundary.
- The Review summary is a live projection of the exact current draft, including edits, skips, destinations, transport,
  privacy, account/repository binding, pairing method, deferred items, and setup consequences.
- Before commit, only local draft writes, bounded read-only source/Project/Server/folder validation and selected-source
  authentication with current owner authorization may run; no Project/destination/history/repository/clone/Settings/sync
  mutation or unrelated provider work occurs.
- Visible Close/Skip remain available and persist the proper resumable or skipped state; retained ui.onboarding.defer
  is compatibility, not an extra required visible CTA; optional Remote Access may be Not now on guided setup, while connect-existing
  may defer the session but cannot claim Ready without a usable reviewed route plan.
- Confirmation dispatches only owner-defined operations and observes owner results; this PlanUnit creates no `cmd.onboarding.*`
  command, provider adapter, discovery engine, pairing authority, transport engine, or repository engine.
- 'DL-259, Jared 2026-10-31: D1 A: the online-service step creates or selects a code repository; onboarding does not
  publish a website, GitHub Pages, GitLab Pages or another site. Local-only Project choices remain valid. D2 A: explicit
  always-on Server setup on this computer, manual private HTTPS, a self-hosted Remote Link gateway, rarer SSH key types,
  China-region AI variants and local AI servers live in Settings, with a clear context-correct pointer from onboarding.
  The ordinary This computer choice remains the easy local-work default. The wizard says AI accounts available in this
  setup, not every AI. Existing Settings routes and owners retain the advanced capabilities. Audit FF-01..12: Review
  binds the exact provider/instance/account and repository or creation target. GitHub Internal requires an eligible enterprise
  organization capability; personal repositories cannot be Internal. GitLab uses the exact personal/group/subgroup namespace
  and instance visibility policy. Bitbucket Cloud binds an authorized workspace and explicit chosen/default Project with
  visibility compatibility; Data Center resolves an actual project key, including a supported personal Project. Azure
  Services binds organization and team Project; Server binds collection URI and team Project; selecting an existing repository
  carries its owner-resolved Project identity. Forgejo/Gitea use Public/Private repository privacy, not a fabricated
  Internal value; Forgejo and Gitea are self-managed only (DL-273). Each requires a real instance profile (DL-273). Provider/owner
  changes invalidate incompatible visibility/container/auth choices; current provider-specific naming and Git ref validation
  precede availability. The selected actual auth method and least-privilege scopes must match the saved instance profile.
  Review shows privacy, target/instance, branch and material creation consequences, with expandable exact details and
  owner-routed Edit links.'
- 'DL-259, Jared 2026-10-31: D2 A: onboarding offers NAS, Google Drive, OneDrive, Amazon S3, Backblaze B2, S3-compatible,
  SFTP and WebDAV backup choices, retaining their exact owner family/profile/locator identity. Azure Blob, Google Cloud
  Storage and REST-server destinations remain available in Settings > Backup & Restore, with a clear pointer. The Backup
  owner still supports all eleven registered families. D2 A: repository object-format selection and its permanence acknowledgement
  belong in Settings, not onboarding. Existing-repository format observation, unknown/capability handling and the Source
  Control owner’s safeguards remain unchanged.'
- 'DL-259 H8: Naming and Review show the actual resolved NFS, SMB or already-connected share/path selected by the source
  owner, preserving its identity instead of displaying an empty local-only field.'
- 'DL-259 late integration, 2026-10-31: for an unnamed Project using the automatic local destination, Name shows the
  base destination plus “in a folder with your Project’s name”. The line inserts the selected Computer’s resolved code.execution.projects-folder destination. Its factory value is execution_host_home_relative Projects, expanded against that actual Host’s home (for example ~/Projects on Unix), never a fixed Documents destination or the initiating Client’s home. A placeholder or unselected suggestion never supplies a chosen
  folder leaf. Typing a name or explicitly choosing a suggestion adds that current draft name; clearing it restores the
  generic line. The local-location picker’s On this computer card names the base destination. Existing folders and selected
  network/mounted/remote sources still display their actual resolved location under H8. These are truthful draft previews
  and create no folder or Project before the reviewed commit.'
- 'DL-259 late integration, 2026-10-31: a typed online-service address belongs to that service and its hosted/self-managed
  variant. Switching choices retains each choice’s own draft text for return and never substitutes another service’s
  address. An untouched or resumed choice resolves its actual current service, default variant and address consistently.
  Only the selected service/variant/address enters the reviewed setup plan. Changing the service, variant or instance
  invalidates incompatible account, repository, visibility and auth/preflight proofs under the existing owners. Remembered
  address text conveys no authentication or readiness and creates no setting, account registry or new durable storage
  family.'
- 'DL-259 late integration, 2026-10-31: the online-copy/import service screen’s displayed selection, Continue availability/reason
  and activation consume one current resolved service/variant/address validation result. A missing or invalid required
  address keeps Continue unavailable, and activation rechecks that same current choice before any navigation, draft acceptance
  or owner dispatch; refusal has no partial effect or crash. Untouched defaults, Review Edit and resumed choices use
  that same interpretation. Protect Connect and restore destination Continue likewise recheck their displayed owner prerequisites
  at activation. Existing domain permission, exact identity, generation and currentness gates remain authoritative; a
  visually enabled button alone never authorizes owner work.'
- 'DL-272 RV-12, 2026-11-01: A service’s name-in-use refusal stays bound to that exact service/instance, owner/place
  and name through Details, Review and retry; a redraw or fresh Review cannot call it available. Creating offers Change
  the name and Review again. GitHub may offer Skip the online copy only before any remote effect; these choices create
  a fresh reviewed attempt, never resume authority for a refused effect.'
- 'DL-272 REVIEW-FIRST-MISSING, 2026-11-01: Review leads with the first missing prerequisite and its owner-correct Fix
  action. It cannot lead with Checked above a plan that cannot be committed.'
- 'DL-272 RV-15, 2026-11-01: Source-control Browser didn’t open? names the real authorization or verification page and
  offers Open the page and Copy address with a fresh fenced wait. It clears stale browser-opened feedback without accepting
  an old authorization result.'
- 'DL-272 P74-IMPORT-HISTORY, 2026-11-01: Bringing in a Project preserves its source history. Import does not describe
  the existing Project as newly empty or replace its history with a new initial history.'
- 'DL-272 P74-READY-ONLINE, 2026-11-01: Ready lists the online copy actually created or brought in, from the settled
  owner result. Skipped or failed online work is not listed as completed.'
- 'DL-272 P74-BACK-SELECTION, 2026-11-01: Back within the same service preserves the selected Project while its context
  remains current; a changed service, instance or owner still invalidates incompatible selection and auth proof.'
- 'DL-272 P21-NEW-NAS-FOLDER, 2026-11-01: A Project targeted at a new NAS folder is described as a new, empty folder.
  Creating makes that selected folder through its filesystem/Project owners after confirmation, before publication; browsing,
  naming and Review create nothing.'
- 'DL-272 P63-ACTION-COPY, 2026-11-01: Review’s lead and Creating’s title describe the actual create, add, bring-in or
  restore action; they do not call every journey Create a Project.'
- 'DL-272 GLM1-SERVICE-LEAD, 2026-11-01: The online-service lead asks which website keeps the online copy and works for
  every supported service, rather than naming only GitHub. It promises repository setup, not website publishing.'
- 'DL-272 M8-CHECK-TOKEN, 2026-11-01: The token validation action says Check token and checks the current protected input
  through the existing auth owner. Opening a token form or typing a token does not mark it Ready.'
- 'DL-273, Jared 2026-11-01: hosted Forgejo is not offered. Forgejo exposes only forgejo_self_managed and requires the
  person’s actual server address; Gitea also exposes only its self-managed variant (DL-273). A retired hosted variant
  value is not a valid current instance, adapter or setup-plan profile and grants no account, repository or connection
  authority. Returning to a self-managed choice still requires its explicit address and current owner verification. Jared
  left repository-restricted Forgejo tokens for now; existing account-based identification, authentication and repository
  selection remain unchanged, with no new restricted-token support admitted.'
- 'DL-273, Jared 2026-11-01: Consume the Forge owner’s narrowed provider admission. Forgejo and Gitea are self-managed
  only; Cursor Origin source control and its native/mirror profiles and inspector are retired. Cursor AI is unchanged.
  generic_git and generic_host remain transport-only, never aliases that restore retired provider, review, CI, auth or
  mirror authority.'
- 'DL-273: Loading or resuming a draft for a retired service clears its obsolete selection and associated authority references and Review; it requires explicit admitted service/address/account selection and fresh owner validation, never a hosted-to-self-managed relabel.'

- 'DL-273: A retired service or variant from saved or uncommitted control state or an incoming action is
  refused at activation before auth, discovery, setup or other owner work, even when the main draft is still
  unpicked.'
- 'FO-22: A resumed session whose retired Source Control choice invalidates its current sign-in, details or repository-list
  step opens the service chooser; the first Back leaves that chooser for the preceding still-valid step instead of reopening
  an invalidated step or looping. Inapplicable source steps stay out of Back; a missing service has human-readable reselection
  feedback and grants no owner authority.'

validation_surfaces:
- Plans/product_onboarding_contracts.schema.json
- Plans/product_onboarding_contract_fixtures.json
- future native four-route
- live-review
- defer/resume
- and pre-review no-effect fixtures
- tests/test_pm_onboarding_phases.py
- tests/test_pm_settings_draft_transfer.py
risk_class: onboarding_hidden_route_or_pre_review_side_effect
reasoning_tier: high
context_scope: onboarding_setup_plan_semantics
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/product_onboarding_contracts.schema.json
- future Product Onboarding native controller
node_compile_hint:
  mode: onboarding_setup_plan_projection_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- user-correction:2026-09-01-onboarding-route-review-semantics
- Plans/product_onboarding_contracts.schema.json
- Concepts/pm7-tools/onboarding_cinematic_source.py
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build/lanes/onb/REPORT.md — GLM Name/Kept in amendment at 7aafb35322;
  product behavior only.
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build/lanes/fields/REPORT.md — GLM online-service validation and
  same-kind sweep; source implementation serviceChoice and address map are lineage only.
- Concepts/onboarding/opus-5.5/src/js/73-screens-ai.js at cf0ae92b9a; 638b68f169 makes phase-skip feedback immediately
  visible. Source DOM keys, callback helpers and demonstration controls are not product APIs.
- DL-272 footage review; integration 7d2dd568be76874ff8b4d3e82bad3701226d248c; lead BATCH-FOOTAGE-REVIEW.md, 2026-11-01.
  Source spellings are lineage, not product API.
- 'Jared 2026-11-01 via PM7 lead: hosted Forgejo is not offered; Forgejo repository-restricted tokens — we can leave
  it for now. Fields8762cda61a658081878344ddff95f9916c1aa0f0 is source lineage only.'
- DL-273, Jared 2026-11-01 via lead1101190655-f8ab; removal of agent-proposed hosted offerings, Cursor AI unchanged.
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens:
- Start a new project
- Open a folder here
- Bring one from online
- Restore a backup
- Local or VPN
- Reverse proxy
- Puppet Master Remote Link
- Do this later
negative_constraints:
- Do not hide a First Project route behind More or Other Project Choices.
- Do not conflate Server, Storage, Client, project-source transport, or restore transport.
- Do not conflate local Safe History, FileSafe, and optional forge hosting.
- Do not add a recognition checkbox or claim reachability establishes trust.
- Do not create new commands, handlers, owner engines, or runtime-readiness evidence in Onboarding.
- Do not expand bounded selected-source access into precommit Project/repository/filesystem/Settings mutation or broad
  provider setup.
```
## Forge/Backup/tsnet Product Onboarding consumer addendum - 2026-09-01

PWIZ-025 consumes PWIZ-021/PWIZ-024's current dependency graph and exact six-stage connect-existing shortcut. Fresh Full Server recovery remains a Bootstrap preflow outside Product Onboarding; it does not turn Restore a backup into a hidden precommit mutation or a Product stage.

### PWIZ-025 - Bootstrap recovery, connector phases, and forge parity

```yaml
plan_unit_id: PWIZ-025
unit_type: integration_contract
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'After safe local Server claim, Bootstrap may offer one `restore_existing_pm_data` branch that invokes
  the Backup/Restore owner''s protected fresh-recovery flow before Product Onboarding begins. Product Onboarding keeps
  its current eleven-stage dependency graph and six-stage connect-existing shortcut and its `Restore a backup` First
  Project route as Project restore; after a confirmed plan creates or opens the first Project, it may project optional
  backup-destination setup and Recovery Kit confirmation. Remote Access setup consumes an owner-qualified PM connector
  operation for the Server or native Client installation with typed connector, IPC, identity, control, authorization,
  private-endpoint, and route-test phases instead of package/component install state. Online-copy choices consume distinct
  Forgejo and Gitea provider/instance profiles and independent repository-hosting versus automation bindings with only
  the selected-source read-only/auth exception before commit; repository mutation and binding remain commit-fenced. QA
  round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Q6/Q7: point to the actual backup before asking to unlock it. A
  Recovery Kit is an untrusted locator plus protected recovery credential, not a storage place, backup payload, NAS password
  or cloud sign-in. Offer the Kit first, then the explicit no-Kit path to a folder, another device/NAS, or a cloud service.
  Continue waits for the selected file/folder/device/account and required fields. Validate the locator/trust and reach/authenticate
  the selected place through its existing owner. An accepted Kit may unlock that backup, but cannot bypass storage authentication.
  Show Unlock the backup only for a still-locked backup without an accepted unlock; name its selected place. Select a
  copy, coverage and preview only afterwards. Repointing invalidates the former unlock and snapshot selection. Owner
  recovery prerequisites, approval, protected secret handling and actual restore/Project commit boundaries remain mandatory;
  only a verified Backup owner result proves unlock or restore. QA2 follow-up N1, integration 6609384fd0; DL-258: A reached
  backup place is bound to the selected service or device, not a reusable signed-in/ready boolean. Choosing another source,
  service, device, Kit or folder invalidates its old reach proof, protected access fields, unlock, copy selection and
  completed bucket check. A late sign-in/check result stays bound to the service/device it authenticated and cannot advance
  a different current choice. The Remote Link endpoint belongs only to the Remote Link route; choosing Only at home/local-or-VPN,
  Tailscale or another route clears it from the reviewed draft. No stale endpoint enters an unrelated route. DL-259,
  Jared 2026-10-31: D7 B supersedes the former no-per-Client-node restriction. Native Puppet Master apps on Windows,
  macOS and Linux have their own built-in Tailscale connection and sign in once through the shared protected auth owner,
  with no separate Tailscale app install. The same signed PM-owned Go tsnet helper is supervised by its owning PM process.
  A Server keeps one active node per stable server_id; a native Client installation keeps one active node per stable
  client_id, independent of Projects, windows, tabs, sessions and Server endpoint selection. Owner-qualified configuration,
  process, IPC, authorization, egress and secure-state references prevent identity/key sharing or duplicate active nodes.
  Native Client nodes provide bounded Dial/stream access only to verified PM endpoints, not arbitrary proxying or a Server
  public listener. Server nodes retain the automatic private listener; Funnel remains Server-only, explicit, off by default
  and unavailable on Headscale. Human approval and reusable connection identity do not grant PM pairing/trust or work
  permission. A plain browser tab has no embedded Tailscale connection: it needs Remote Link or a private endpoint reachable
  through the device’s own Tailscale connection. It cannot be enrolled by a browser sign-in. Existing user-managed host
  Tailscale stays external and unmanaged. Audit FF-13..18: backup and restore bind exact service, account/profile, endpoint/region
  when applicable, repository and path/bucket/prefix/drive/folder before listing snapshots or claiming readiness. AWS,
  B2 and S3-compatible services remain distinct; temporary credentials include the protected session token when required.
  Drive and OneDrive select an owner-resolved destination or explicit app folder and retain tenant/drive context when
  applicable. WebDAV and SFTP remain separate protocol families. An empty catalog stays empty rather than falling back
  to another destination. The Backup owner exposes its registered destination/profile choices. Changing transport or
  locator invalidates old subchoices and checks. Recovery Kit is private key/locator material, not backup bytes or a
  six-word format; only verified owner results prove restore/unlock. Audit SCR: selected Server, initiating Client, execution
  host, source/storage profile and route are separate stable identities across the wizard, shell, Settings and status
  projections. Pairing adoption requires exact Server/Client/session/generation and explicit owner approval; Back/change
  cancels stale work. Raw pairing codes/QR payloads stay ephemeral, never ordinary durable draft fields. Unpaired discovery
  exposes only minimal Server identity/capability data, not Project/user metadata. Copy links come from verified endpoint/invitation
  results, not a display-name slug. Existing-client and selected-source failures expose bounded retry/new-request/defer/return
  without accepting stale authority. Unclaimed cloud bootstrap stays private; NAS/container setup requires a release-owned
  compatible recipe, durable roots/mount/permission proof and an install-guide pointer. Full recovery follows safe Bootstrap
  and Backup preview, identity/collision/recovery-safe checks; it never auto-activates public routes or work. DL-259
  H3/D6: SMB credential copy follows the authorized secure keychain policy for that share and host. It never calls SMB
  sign-in SSH key installation or promises never saved when a secure-store credential is retained. One-time SSH installation
  secrets and protected unlock inputs retain their own no-store boundaries. DL-259 DESKTOP-RESTORE-1 A, Jared 2026-10-31:
  the native desktop performs the first owner claim of its dormant local Server through a protected direct local handoff,
  with no code for the person to type. The Server owner binds that initial owner-claim authorization to its discovery_observation_id,
  pairing_session_id and identity_fingerprint for the existing cmd.server.claim request and exact current permission/generations.
  Ordinary Clients, browser state and loopback reachability cannot manufacture this protected native authority. Claim
  then separate cmd.server.bootstrap.start must complete for the actual local Server, its durable roots/mounts and immutable
  execution baseline before cmd.restore.server_full. Backup maintenance/recovery authority, exact-target verification,
  paused restore and separate pairing/remote activation remain required. Reuse current verified prerequisites when already
  satisfied; dormant capability alone is never a claim or bootstrap receipt. DL-259 srv final, 2026-10-31: Creating observes
  only the reviewed Project creation/open/restore result and its actual prerequisites. It does not run optional remote-access
  configuration. After that owner settlement, a separate postcommit remote-setup view inside automatic_preparation runs
  any requested Remote Access continuation, before the normal provider/Free Models continuation; the eleven-stage graph
  is unchanged. Tailscale/Headscale authorization, new Remote Link output, and configuration-file/export or existing-proxy
  checks (CERT-1 / srv C1) use their existing domain owners, approvals and truthful results. Later always finishes onboarding
  and leaves the committed Project intact: it does not wait for optional setup, certify it, undo owner effects or invent
  readiness. Unstarted setup is deferred; any already-started work obeys the owner’s existing cancel/background rules,
  and the app shows its actual result or pending state. Existing whole-session ui.onboarding.skip/close semantics supply
  this exit without a new mutation command. DL-259 CERT-1, Jared 2026-10-31: Puppet Master generates the proxy configuration;
  the person handles certificates and signing on their own systems. PM does not select, hold, validate, issue or sign
  those certificates, and admits no certificate-profile field or selector command. No certificate selection/validation
  is a prerequisite to configuration generation, route activation or Ready. Generation proves only that the configuration
  artifact was produced. Route Ready reports the actual PM-owner checks performed: endpoint reachability, protocol/API
  compatibility, expected Server identity and pairing/auth, and the applicable WebSocket, stream, transfer, deep-link
  and callback checks. It never claims that a certificate is valid. Existing secure-transport, public-exposure consent,
  identity and reachability requirements remain; missing or failed actual route checks cannot be called successful. DL-259
  CLOUD-1 A, Jared 2026-10-31: the person uses an explicit cloud-provider console or local-bootstrap handoff and its
  one-time Server setup code to claim a new cloud computer. The Server owner checks and consumes the code through the
  protected local/private bootstrap handoff. Its initial owner-claim authorization is bound to the existing discovery_observation_id,
  pairing_session_id and identity_fingerprint handed to cmd.server.claim, with the command’s current permission and generation
  fences. The tuple references owner-verified authority; guessed IDs, an address or a caller-provided success flag are
  not proof. Raw setup code never enters the ordinary command payload, stored setup plan, logs or receipts. No public
  unclaimed setup, automated provider-console/SSH provisioning or implicit tailnet enrollment is admitted. cmd.server.bootstrap.start
  remains separate after successful claim. DL-259 REMOTE-CODE-1 A, Jared 2026-10-31: the Remote Link owner issues and
  checks its protected HTTPS link or opaque short code. Decide the actual code grammar, normalization/case behavior,
  expiry/abuse policy and raw-code resolution protocol immediately before building PM, alongside D4’s pre-build checks;
  no grammar or sample code is pinned in canon. Preserve the owner-defined representation, reject empty input, and treat
  nonblank text as unverified draft rather than identity, pairing or Ready proof. After Review, the trusted owner validates/resolves
  it before the existing open and Server identity/pairing continuation. Unknown, expired or unresolvable input fails
  closed without another-Server fallback. This accepted pre-build verification point is not an unanswered product choice
  or a wizard caveat. DL-259 CLOUD-1 / srv C2 A, Jared 2026-10-31: onboarding claims a new cloud computer through the
  provider-console/local-bootstrap one-time setup-code handoff. That initial claim route asks for the code, not a Server
  address, and does not discover unclaimed cloud computers over the network. The Server owner’s protected authorization
  and existing exact proof tuple still gate claim; no public unclaimed setup is exposed. DL-259 FO-7, 2026-10-31: accepting
  an owner’s approval or rejection finishes that exact pairing request/generation in the view. Clear its obsolete warning
  and render the answered result; later refreshes must not re-adopt the consumed result as a new request or show a false
  used-answer warning. The answered view offers a fresh code/request rather than Check again for the completed one. A
  fresh invitation starts a new generation; exact Server/Client/session/generation, matching-identity confirmation, permission,
  expiry and genuine replay rejection remain. Rejecting a later request cannot remove a Client already approved by an
  earlier request. A view marker never grants trust or bypasses the Server owner. DL-259 FO-10 final, 2026-10-31: on
  Connect’s route screen, disabled Continue gives an actionable reason for the selected route’s visible input before
  an unresolved Server-choice reason. Web address and Remote Link use that field’s current missing/invalid-address result;
  an address typed instead of the found list asks for the address when empty and explains when no Puppet Master answers,
  with a route back to the list. Say Choose your Puppet Master only while the found-Server choice list is shown. Pip’s
  feedback conveys the same cause. These screen/status words stay single in Plain English and Expert (DL-126); only tips/help
  have two versions. Reason priority changes no validation, route identity, readiness, pairing or permission gate and
  admits no address/Remote Link grammar. DL-271 FO-12, 2026-10-31: Protect’s missing-access guidance is count-neutral:
  ask for the access details without claiming a fixed number of fields. The selected Backup destination family, auth
  method and credential mode determine the actual required fields and validation through their existing owner. Changing
  the line never omits a required credential, locator, region or temporary-session value and never turns incomplete access
  into an available Connect action. DL-271 Unlock wording, 2026-10-31: ask for your recovery phrase, rather than six
  words or another fixed word count. The Recovery Kit is not a six-word format (PWIZ-025/BRS-018); the Backup owner still
  defines and verifies the real protected recovery material and its exact source/target binding. The wording admits no
  new phrase format, key derivation, unlock proof or weaker secret-handling rule. DL-271 weak-key eligibility, 2026-10-31:
  Choose a key may list a DSA or RSA-1024 key as Too weak to use, but it cannot be selected, used as a default, advanced
  or installed. The refusal reads Older key type — too weak to use. Check this eligibility before an existing authorization,
  matching prior profile or passphrase/unlock state; those cannot make a weak key usable. A retained weak selection must
  be replaced by an owner-eligible key before the flow advances. Other keys keep their existing owner checks, identity
  binding and custody; the shared list never exposes or moves a private half. DL-271 initial request waiting, 2026-10-31:
  while the current invitation is live and no device request has arrived, Your Server is ready shows No requests yet
  with Check again. Checking re-reads the current owner run; a real arriving request also updates that view. This neutral
  state is not an error and invents no candidate, approval or trust. Continue retains its existing Server-ready gates.
  Keep it distinct from DL-259 FO-7’s answered approval/rejection: a completed request stays answered, and a fresh request
  requires the existing new-code/new-generation route.


  DL-272 RV-9, 2026-11-01: An expired or denied sign-in is over: retry returns to the person’s sign-in with its old answer
  and completion cleared and a fresh owner attempt. Other failures retry their own step, preserving settled work and
  rejecting late results from superseded attempts.


  DL-272 RV-10, 2026-11-01: A new cloud Server defaults to Tailscale. Its alternative private route is an existing VPN/private
  network, not the home network; route wording and review describe how that Server is actually reached.


  DL-272 READY-REMOTE-LATER, 2026-11-01: Ready says when a way in was left for later and does not mark that route active
  or undo the committed Project.


  DL-272 VPN-REVIEW, 2026-11-01: Review describes a VPN-found Server as reached through the current VPN rather than the
  home network. Reachability still grants no pairing or work authority.


  DL-272 RV-3: the native Client’s explicit protected Sign in precedes its chosen network’s Server list under RAS-014/015;
  all other mutation/approval/commit fences remain. Source-control token permissions and runtime access remain distinct.
  BRS-032 owns backup destination family/locator and policy preview before sign-in, safe test, Use existing, daily Standard seed and Advanced choices; backup/Kit setup may be left for later without reversing committed Project work. The destination check identifies a NAS regardless of SSH, paired PM, SMB, NFS, mount or same-device Server route. Restore from a cloud destination carries its actual cloud transport/family rather than mounted. PJCT-010 recovery includes admitted create/fork chains; it never substitutes delete or repeat-create for reconciliation.'
gui_related: true
gui_classification_reason: This unit defines visible Bootstrap recovery choice, onboarding owner phases, provider
  choices, protected handoffs, progress, exact return, and disabled/error states.
depends_on:
- PWIZ-021
- PWIZ-024
- SRV-013
- BRS-012
- BRS-013
- BRS-014
- BRS-016
- RAS-015
- FGI-012
- SCS-013
unblocks: []
acceptance_criteria:
- The canonical Product Onboarding graphs remain the current eleven-stage dependency graph and exact six-stage connect-existing
  shortcut. `restore_existing_pm_data` is represented outside those enums as a Bootstrap handoff after safe local claim
  and before Product Onboarding.
- Bootstrap fresh recovery does not require an old Server Catalog, a prior Project, model/provider authentication, or
  a new onboarding command family; it uses Backup-owned destination, protected sign-in, Recovery Kit/unlock, immutable
  snapshot inspection, preview, apply, and recovery receipts.
- Full Server recovery begins recovery-safe, never auto-runs hooks, push, Goals, schedules, public ingress, or duplicate
  Server/connector identity, and reaches Product Onboarding only after truthful completion or explicit decline/defer.
- '`Restore a backup` in `first_project` remains a Project restore intent. It writes only the local draft before Review,
  dispatches only after confirmation, and never aliases the Bootstrap full-recovery branch.'
- Optional destination setup and Recovery Kit confirmation appear only after the confirmed owner work has established
  the first Project. They route Backup-owned protected operations and never expose key bytes, claim PM escrow, or mark
  acknowledgement as recovery proof.
- The visible Tailscale card uses exact copy `Tailscale` / `Built into Puppet Master`, with normal `Not connected` and
  `Set Up`; no install, package, daemon, sidecar, Serve-toggle, WSL, or already-authenticated-host-profile prerequisite
  appears.
- Hosted connector work projects the durable Server-owned phases Starting Puppet Master connection, Opening Tailscale
  sign-in, Waiting for authorization, Waiting for device approval, Creating private address, Testing web UI, API, and
  live connection, and Ready; cancel, denial, expiry, device approval, reauth, crash, corruption, mismatch, and route
  failure remain distinct.
- Self-hosted Headscale collects the owner-approved control URL and protected enrollment method, never offers Funnel,
  and reports certificate/version/reachability/registration capability truth independently.
- The Server-owned connector authorization/setup operation survives refresh, Client loss, and Client change. Protected
  browser contents, cookies, codes, and credentials remain bound to an authorized current Client handoff and are never
  inherited by another Client merely because the durable operation continues.
- Connect-existing is route-first. Before Review, bounded discovery and the explicit native-Client sign-in of DL-272
  RV-3 may run; endpoint mutation/test, Server identity acceptance and PM pairing/trust still require confirmed Review
  and exact return/currentness.
- '`Bring one from online` and optional online copy expose Forgejo and Gitea as separate forge provider/instance choices
  with exact custom endpoint/trust/account identity. Repository hosting and automation binding may differ; Git-ready/API-unavailable
  stays a valid truthful plan and never fabricates Actions.'
- No command or EventRecord family is created here. Consumed packet commands remain handler_unavailable and event-silent
  with expected_event_types=[] until owner and central integration exist; concept/static state never proves owner work,
  native Slint execution, provider readiness, recovery, or security.
- 'QA round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Q6/Q7: point to the actual backup before asking to unlock it.
  A Recovery Kit is an untrusted locator plus protected recovery credential, not a storage place, backup payload, NAS
  password or cloud sign-in. Offer the Kit first, then the explicit no-Kit path to a folder, another device/NAS, or a
  cloud service. Continue waits for the selected file/folder/device/account and required fields. Validate the locator/trust
  and reach/authenticate the selected place through its existing owner. An accepted Kit may unlock that backup, but cannot
  bypass storage authentication. Show Unlock the backup only for a still-locked backup without an accepted unlock; name
  its selected place. Select a copy, coverage and preview only afterwards. Repointing invalidates the former unlock and
  snapshot selection. Owner recovery prerequisites, approval, protected secret handling and actual restore/Project commit
  boundaries remain mandatory; only a verified Backup owner result proves unlock or restore.'
- 'QA2 follow-up N1, integration 6609384fd0; DL-258: A reached backup place is bound to the selected service or device,
  not a reusable signed-in/ready boolean. Choosing another source, service, device, Kit or folder invalidates its old
  reach proof, protected access fields, unlock, copy selection and completed bucket check. A late sign-in/check result
  stays bound to the service/device it authenticated and cannot advance a different current choice. The Remote Link endpoint
  belongs only to the Remote Link route; choosing Only at home/local-or-VPN, Tailscale or another route clears it from
  the reviewed draft. No stale endpoint enters an unrelated route.'
- 'DL-259, Jared 2026-10-31: D7 B supersedes the former no-per-Client-node restriction. Native Puppet Master apps on
  Windows, macOS and Linux have their own built-in Tailscale connection and sign in once through the shared protected
  auth owner, with no separate Tailscale app install. The same signed PM-owned Go tsnet helper is supervised by its owning
  PM process. A Server keeps one active node per stable server_id; a native Client installation keeps one active node
  per stable client_id, independent of Projects, windows, tabs, sessions and Server endpoint selection. Owner-qualified
  configuration, process, IPC, authorization, egress and secure-state references prevent identity/key sharing or duplicate
  active nodes. Native Client nodes provide bounded Dial/stream access only to verified PM endpoints, not arbitrary proxying
  or a Server public listener. Server nodes retain the automatic private listener; Funnel remains Server-only, explicit,
  off by default and unavailable on Headscale. Human approval and reusable connection identity do not grant PM pairing/trust
  or work permission. A plain browser tab has no embedded Tailscale connection: it needs Remote Link or a private endpoint
  reachable through the device’s own Tailscale connection. It cannot be enrolled by a browser sign-in. Existing user-managed
  host Tailscale stays external and unmanaged. Audit FF-13..18: backup and restore bind exact service, account/profile,
  endpoint/region when applicable, repository and path/bucket/prefix/drive/folder before listing snapshots or claiming
  readiness. AWS, B2 and S3-compatible services remain distinct; temporary credentials include the protected session
  token when required. Drive and OneDrive select an owner-resolved destination or explicit app folder and retain tenant/drive
  context when applicable. WebDAV and SFTP remain separate protocol families. An empty catalog stays empty rather than
  falling back to another destination. The Backup owner exposes its registered destination/profile choices. Changing
  transport or locator invalidates old subchoices and checks. Recovery Kit is private key/locator material, not backup
  bytes or a six-word format; only verified owner results prove restore/unlock. Audit SCR: selected Server, initiating
  Client, execution host, source/storage profile and route are separate stable identities across the wizard, shell, Settings
  and status projections. Pairing adoption requires exact Server/Client/session/generation and explicit owner approval;
  Back/change cancels stale work. Raw pairing codes/QR payloads stay ephemeral, never ordinary durable draft fields.
  Unpaired discovery exposes only minimal Server identity/capability data, not Project/user metadata. Copy links come
  from verified endpoint/invitation results, not a display-name slug. Existing-client and selected-source failures expose
  bounded retry/new-request/defer/return without accepting stale authority. Unclaimed cloud bootstrap stays private;
  NAS/container setup requires a release-owned compatible recipe, durable roots/mount/permission proof and an install-guide
  pointer. Full recovery follows safe Bootstrap and Backup preview, identity/collision/recovery-safe checks; it never
  auto-activates public routes or work.'
- 'DL-259 H3/D6: SMB credential copy follows the authorized secure keychain policy for that share and host. It never
  calls SMB sign-in SSH key installation or promises never saved when a secure-store credential is retained. One-time
  SSH installation secrets and protected unlock inputs retain their own no-store boundaries.'
- 'DL-259 DESKTOP-RESTORE-1 A, Jared 2026-10-31: the native desktop performs the first owner claim of its dormant local
  Server through a protected direct local handoff, with no code for the person to type. The Server owner binds that initial
  owner-claim authorization to its discovery_observation_id, pairing_session_id and identity_fingerprint for the existing
  cmd.server.claim request and exact current permission/generations. Ordinary Clients, browser state and loopback reachability
  cannot manufacture this protected native authority. Claim then separate cmd.server.bootstrap.start must complete for
  the actual local Server, its durable roots/mounts and immutable execution baseline before cmd.restore.server_full.
  Backup maintenance/recovery authority, exact-target verification, paused restore and separate pairing/remote activation
  remain required. Reuse current verified prerequisites when already satisfied; dormant capability alone is never a claim
  or bootstrap receipt.'
- 'DL-259 srv final, 2026-10-31: Creating observes only the reviewed Project creation/open/restore result and its actual
  prerequisites. It does not run optional remote-access configuration. After that owner settlement, a separate postcommit
  remote-setup view inside automatic_preparation runs any requested Remote Access continuation, before the normal provider/Free
  Models continuation; the eleven-stage graph is unchanged. Tailscale/Headscale authorization, new Remote Link output,
  and configuration-file/export or existing-proxy checks (CERT-1 / srv C1) use their existing domain owners, approvals
  and truthful results. Later always finishes onboarding and leaves the committed Project intact: it does not wait for
  optional setup, certify it, undo owner effects or invent readiness. Unstarted setup is deferred; any already-started
  work obeys the owner’s existing cancel/background rules, and the app shows its actual result or pending state. Existing
  whole-session ui.onboarding.skip/close semantics supply this exit without a new mutation command.'
- 'DL-259 CERT-1, Jared 2026-10-31: Puppet Master generates the proxy configuration; the person handles certificates
  and signing on their own systems. PM does not select, hold, validate, issue or sign those certificates, and admits
  no certificate-profile field or selector command. No certificate selection/validation is a prerequisite to configuration
  generation, route activation or Ready. Generation proves only that the configuration artifact was produced. Route Ready
  reports the actual PM-owner checks performed: endpoint reachability, protocol/API compatibility, expected Server identity
  and pairing/auth, and the applicable WebSocket, stream, transfer, deep-link and callback checks. It never claims that
  a certificate is valid. Existing secure-transport, public-exposure consent, identity and reachability requirements
  remain; missing or failed actual route checks cannot be called successful.'
- 'DL-259 CLOUD-1 A, Jared 2026-10-31: the person uses an explicit cloud-provider console or local-bootstrap handoff
  and its one-time Server setup code to claim a new cloud computer. The Server owner checks and consumes the code through
  the protected local/private bootstrap handoff. Its initial owner-claim authorization is bound to the existing discovery_observation_id,
  pairing_session_id and identity_fingerprint handed to cmd.server.claim, with the command’s current permission and generation
  fences. The tuple references owner-verified authority; guessed IDs, an address or a caller-provided success flag are
  not proof. Raw setup code never enters the ordinary command payload, stored setup plan, logs or receipts. No public
  unclaimed setup, automated provider-console/SSH provisioning or implicit tailnet enrollment is admitted. cmd.server.bootstrap.start
  remains separate after successful claim.'
- 'DL-259 REMOTE-CODE-1 A, Jared 2026-10-31: the Remote Link owner issues and checks its protected HTTPS link or opaque
  short code. Decide the actual code grammar, normalization/case behavior, expiry/abuse policy and raw-code resolution
  protocol immediately before building PM, alongside D4’s pre-build checks; no grammar or sample code is pinned in canon.
  Preserve the owner-defined representation, reject empty input, and treat nonblank text as unverified draft rather than
  identity, pairing or Ready proof. After Review, the trusted owner validates/resolves it before the existing open and
  Server identity/pairing continuation. Unknown, expired or unresolvable input fails closed without another-Server fallback.
  This accepted pre-build verification point is not an unanswered product choice or a wizard caveat.'
- 'DL-259 CLOUD-1 / srv C2 A, Jared 2026-10-31: onboarding claims a new cloud computer through the provider-console/local-bootstrap
  one-time setup-code handoff. That initial claim route asks for the code, not a Server address, and does not discover
  unclaimed cloud computers over the network. The Server owner’s protected authorization and existing exact proof tuple
  still gate claim; no public unclaimed setup is exposed.'
- 'DL-259 FO-7, 2026-10-31: accepting an owner’s approval or rejection finishes that exact pairing request/generation
  in the view. Clear its obsolete warning and render the answered result; later refreshes must not re-adopt the consumed
  result as a new request or show a false used-answer warning. The answered view offers a fresh code/request rather than
  Check again for the completed one. A fresh invitation starts a new generation; exact Server/Client/session/generation,
  matching-identity confirmation, permission, expiry and genuine replay rejection remain. Rejecting a later request cannot
  remove a Client already approved by an earlier request. A view marker never grants trust or bypasses the Server owner.'
- 'DL-259 FO-10 final, 2026-10-31: on Connect’s route screen, disabled Continue gives an actionable reason for the selected
  route’s visible input before an unresolved Server-choice reason. Web address and Remote Link use that field’s current
  missing/invalid-address result; an address typed instead of the found list asks for the address when empty and explains
  when no Puppet Master answers, with a route back to the list. Say Choose your Puppet Master only while the found-Server
  choice list is shown. Pip’s feedback conveys the same cause. These screen/status words stay single in Plain English
  and Expert (DL-126); only tips/help have two versions. Reason priority changes no validation, route identity, readiness,
  pairing or permission gate and admits no address/Remote Link grammar.'
- 'DL-271 FO-12, 2026-10-31: Protect’s missing-access guidance is count-neutral: ask for the access details without claiming
  a fixed number of fields. The selected Backup destination family, auth method and credential mode determine the actual
  required fields and validation through their existing owner. Changing the line never omits a required credential, locator,
  region or temporary-session value and never turns incomplete access into an available Connect action.'
- 'DL-271 Unlock wording, 2026-10-31: ask for your recovery phrase, rather than six words or another fixed word count.
  The Recovery Kit is not a six-word format (PWIZ-025/BRS-018); the Backup owner still defines and verifies the real
  protected recovery material and its exact source/target binding. The wording admits no new phrase format, key derivation,
  unlock proof or weaker secret-handling rule.'
- 'DL-271 weak-key eligibility, 2026-10-31: Choose a key may list a DSA or RSA-1024 key as Too weak to use, but it cannot
  be selected, used as a default, advanced or installed. The refusal reads Older key type — too weak to use. Check this
  eligibility before an existing authorization, matching prior profile or passphrase/unlock state; those cannot make
  a weak key usable. A retained weak selection must be replaced by an owner-eligible key before the flow advances. Other
  keys keep their existing owner checks, identity binding and custody; the shared list never exposes or moves a private
  half.'
- 'DL-271 initial request waiting, 2026-10-31: while the current invitation is live and no device request has arrived,
  Your Server is ready shows No requests yet with Check again. Checking re-reads the current owner run; a real arriving
  request also updates that view. This neutral state is not an error and invents no candidate, approval or trust. Continue
  retains its existing Server-ready gates. Keep it distinct from DL-259 FO-7’s answered approval/rejection: a completed
  request stays answered, and a fresh request requires the existing new-code/new-generation route.'
- 'DL-272 RV-9, 2026-11-01: An expired or denied sign-in is over: retry returns to the person’s sign-in with its old
  answer and completion cleared and a fresh owner attempt. Other failures retry their own step, preserving settled work
  and rejecting late results from superseded attempts.'
- 'DL-272 RV-10, 2026-11-01: A new cloud Server defaults to Tailscale. Its alternative private route is an existing VPN/private
  network, not the home network; route wording and review describe how that Server is actually reached.'
- 'DL-272 READY-REMOTE-LATER, 2026-11-01: Ready says when a way in was left for later and does not mark that route active
  or undo the committed Project.'
- 'DL-272 VPN-REVIEW, 2026-11-01: Review describes a VPN-found Server as reached through the current VPN rather than
  the home network. Reachability still grants no pairing or work authority.'
- 'DL-272 RV-3: the native Client’s explicit protected Sign in precedes its chosen network’s Server list under RAS-014/015;
  all other mutation/approval/commit fences remain. Source-control token permissions and runtime access remain distinct.'
validation_surfaces:
- Plans/product_onboarding_contracts.schema.json
- Plans/product_onboarding_contract_fixtures.json
- Plans/backup_restore_system_contracts.schema.json
- Plans/remote_access_system_contracts.schema.json
- Plans/forge_integration_contracts.schema.json
- future pre-Bootstrap recovery/no-old-Catalog/no-provider-auth fixtures
- current phase-census and bounded selected-source precommit negative fixtures; native execution not_run
- future connector refresh/Client-loss/protected-handoff and Forgejo/Gitea parity fixtures
risk_class: onboarding_stage_drift_or_pre_review_owner_effect
reasoning_tier: high
context_scope: product_onboarding_cross_owner_handoffs
implementation_surfaces:
- Plans/Planning_Wizard.md
- future Product Onboarding and Bootstrap projection controllers
node_compile_hint:
  mode: onboarding_cross_owner_consumer_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- scratchpad/pm-forge-backup-tsnet-post-integration-2026-09-01/agent_reports/backup_cross_owner_patch_map.md#4.2
- scratchpad/pm-forge-backup-tsnet-post-integration-2026-09-01/agent_reports/live_forge_reconciliation.md#onboarding-schema-and-fixtures
- scratchpad/pm-forge-backup-tsnet-post-integration-2026-09-01/agent_reports/live_tsnet_reconciliation.md#product-onboarding
- packet:03_ORIGIN_FORGEJO_GITEA_AND_PROVIDER_PROFILES.md#FORGE-004
- packet:10_RESTORE_BROWSE_RETRIEVE_GUI_AND_SAFETY.md
- packet:12_BACKUP_SETTINGS_ONBOARDING_DOCTOR.md#BGUI-004
- packet:tsnet/04_GUI_ONBOARDING_DOCTOR_DELTAS.md
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build/DECISIONS-ONBOARDING.md (Owner questions, Jared 2026-10-31;
  DL-259)
- PM7 FO-10 final 03a02a178b1c386488b4a6f7865f9172cca7990c, merged integration 619cd29955; lead 1031184303-22ee
  and srv/final-onb FO-10 reports. 67-screens-connect.js routeReason/c-route foot and pip.oops copy keys are source
  lineage, not native API/error-grammar admission.
- 'PM7 final batch, lead 1031214952-2d19 (2026-10-31), integration 2819a3def0: FO-11 2a3661f021; FO-12/Unlock 4c6305553d;
  weak-key/waiting view dfbaacbad7. Provider/onboarding/server reports are source lineage only; no concept host,
  seeded situation, artificial delay or helper API is a product requirement. Lead 1031215509-a74e confirms unconditional
  weak-key refusal.'
- DL-272 footage review; integration 7d2dd568be76874ff8b4d3e82bad3701226d248c; lead BATCH-FOOTAGE-REVIEW.md, 2026-11-01.
  Source spellings are lineage, not product API.
- DL-272 footage review; integration 7d2dd568be76874ff8b4d3e82bad3701226d248c; lead BATCH-FOOTAGE-REVIEW.md, 2026-11-01.
  Source spellings are lineage, not product API.
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens:
- restore_existing_pm_data
- Restore a backup
- Tailscale
- Built into Puppet Master
- review_setup_plan
- automatic_preparation
- Forgejo
- Gitea
- handler_unavailable
- expected_event_types=[]
negative_constraints:
- This recovery/connector consumer does not add, remove or reorder PWIZ-021's current stage graph.
- Do not run recovery, connector, repository, filesystem, Server, pairing, trust or route mutation before confirmed Review.
  PWIZ-021 admits selected-source authentication/read-only preflight and DL-272 RV-3 admits only explicit native-Client
  connection sign-in; this consumer neither forbids that narrow admission nor broadens it into other account/forge mutations.
- Do not model the PM connector as a full Tailscale install, host daemon, sidecar, WSL node, Project node, or reusable
  host session.
- Do not merge Bootstrap Full Server recovery with the Product Project-restore route.
- Do not conflate Forgejo with Gitea or repository hosting with automation binding.
- Do not expose protected authentication or Recovery Key content in durable Onboarding state, recordings, logs, Chat,
  Usage, or agent context.
- Do not claim native/runtime/provider/recovery/security completion from Plans, schemas, fixtures, or PMConcept7.
owner_boundary_notes:
- Planning Wizard owns Product Onboarding orchestration, local draft/session/continuation, and owner projection;
  Server Claim/Bootstrap, Backup/Restore, Remote Access, Source Control/Forge, and auth owners retain effects and
  truth.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/Server_System.md
- Plans/Backup_Restore_System.md
- Plans/Remote_Access_System.md
- Plans/Forge_Integrations.md
- Plans/Source_Control_System.md
```

## Notebook Topic Research Addendum (2026-09-05)

Packet `PM-WNC-2026-09-05-v1`. Topic agents may keep scoped Working Notebooks for research progress and rejected directions and may continue across fresh context windows, but the Planning Run ledger remains the canonical record: topic_id-scoped ledger records and global cross-topic decisions/constraints are still written at their owned boundaries, ledger-to-Plan compilation and PlanUnit preparation consume ledger records (not notes), and Approve And Build authority is untouched. Future WorkNode integration with notebooks is described only as readiness metadata; this packet creates no WorkNodes, NodeSeeds, or candidates.

```yaml
plan_unit_id: PWIZ-026
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: Topic agents may use scoped Working Notebooks and fresh context windows for research, but topic ledger records, cross-topic decisions, compilation inputs, and Approve And Build authority remain ledger-owned and unchanged. Notebook content never becomes compile authority, and future WorkNode integration is readiness metadata only with no nodes created.
gui_related: false
gui_classification_reason: Planning Wizard authority semantics are workflow behavior, not GUI work.
depends_on: [PWIZ-025, PLS-022]
unblocks: []
acceptance_criteria:
  - Topic requirements and corrections are captured in Planning Run ledger records, not only in notes.
  - Future WorkNode integration is specified without creating any nodes.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: compile_authority_drift
reasoning_tier: standard
context_scope: planning_wizard
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Planning_Ledger_System.md, Plans/Plan_To_Node_Compilation.md]
node_compile_hint: {mode: workflow_contract_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_packet:PM-WNC-2026-09-05-v1:WNC-I05
  - source_packet:PM-WNC-2026-09-05-v1:WNC-A41
preserved_exact_tokens: ["Planning Run ledger", "Approve And Build", "no nodes created"]
negative_constraints:
  - Do not create WorkNodes, NodeSeeds, or candidates from notebook integration.
owner_hints: [Plans/Planning_Wizard.md, Plans/Planning_Ledger_System.md]
```

ContractRef: ContractName:Plans/Planning_Wizard.md, ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_To_Node_Compilation.md


## DL-036 research and audit decision review in planning - 2026-09-09

When research or audit in a PlanningRun produces product choices, the existing embedded Assistant Chat receives the complete decision-packet artifact, and its items are presented as typed decision cards in the decision cards panel (PWIZ-133, under Plans/Decision_Log.md#DL-2624): an overview of every waiting card and one detailed card at a time, which the user picks and answers. The packet remains openable throughout review. This is a decision handoff within topic research, audit/repair and amendment work, not a new planning mode, independent ledger or execution controller. Planning Wizard consumes the typed packet/item identities and recorded dispositions through the Chat, Contracts and Storage owners; ordinary research evidence alone creates no user disposition.

Approve, given by choosing an option that changes the plan, authorizes planning the exact reviewed option through the existing topic graph and ledger. Deny, given by choosing the option that keeps the plan as it is, excludes the proposal from accepted scope while retaining its source and disposition. Deny with changes, given by choosing None of these, something else, retains the user's exact requested change and routes it through existing clarification/immutable Planning Amendment and impact rules; it does not approve either the original or the changed proposal. Ask a question routes the inquiry through the owning agent/research path, leaves the same item pending, and re-presents it with the correlated answer. An answer recorded through Accept all suggested answers (PWIZ-133) is consumed exactly as the same response given on the card. A card that was not asked carries no disposition: it never enters approved scope, and PWIZ-010 says how the pack carries it (PWIZ-133). Unaffected planning may continue under existing dependencies, but pending or denied items cannot silently enter approved scope. Existing PWIZ-005 invalidation and PRD immutability rules still apply.

The recorded decision is consumed before asking again. Dismissal, closing the decision cards panel, expiration of a questionnaire presentation, thread/window reload and wizard resume do not erase settled dispositions or turn pending into denial. Resolving a question round is distinct from resolving its pending decision. Exact requested changes and later reviewed revisions retain lineage; a changed proposal is never treated as approved because its predecessor was discussed. Feature planning approval does not freeze an ApprovedPlanPack, launch Plan Compile or execute work. The separate final Approve And Build transaction remains owned by PWIZ-010 and PWIZ-014.

ContractRef: ContractName:Plans/Decision_Log.md#DL-036, ContractName:Plans/Decision_Log.md#DL-2624, ContractName:Plans/Planning_Wizard.md#PWIZ-133, ContractName:Plans/assistant-chat-design.md#ACD-459, ContractName:Plans/Contracts_V0.md#CV-328, ContractName:Plans/storage-plan.md#SP-258, ContractName:Plans/FinalGUISpec.md#F3-550, ContractName:Plans/UI_Command_Catalog.md#UCC-161, ContractName:Plans/UI_Wiring_Rules.md#UIW-022, ContractName:Plans/Wiring_Matrix.md#WM-053

### PWIZ-027 - Research Decision Dispositions Into Topics And Amendments

```yaml
plan_unit_id: PWIZ-027
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Research/audit decision packets are reviewed as typed decision cards in the decision cards panel (PWIZ-133)
  during PlanningRun topic, audit and amendment work, with the packet artifact in the existing embedded Assistant
  Chat. Planning Wizard consumes recorded exact-item dispositions: approval permits planning the chosen option only,
  denial excludes the proposal and keeps the plan as it is, denial with changes preserves the exact requested change
  for existing amendment processing without approving the changed proposal, and questions keep the same item pending
  until a user disposition. An answer recorded through Accept all suggested answers is consumed like the same response
  given on the card, and a card that was not asked carries no disposition. The final Approve And Build authority
  remains separate.'
gui_related: true
gui_classification_reason: Defines the visible planning handoff and decision-card presentation or its user approval
  boundary.
split_recommended: false
depends_on:
- PWIZ-003
- PWIZ-005
- PWIZ-010
- PWIZ-014
- ACD-459
- CV-328
- SP-258
- PWIZ-133
- DL-2624
unblocks: []
acceptance_criteria:
- The full artifact contains every review item and remains openable through cmd.nav.open_subject before, during
  and after individual card responses; opening it neither advances the review nor changes a disposition.
- Topic research, audit findings and amendments route product choices as typed decision cards through the decision
  cards panel (PWIZ-133), one detailed card at a time, with exact typed packet/item/revision and source lineage.
  Existing general questionnaires remain multi-question and are not forced into this presentation.
- Approve, an option that changes the plan, adds the chosen option to authorized topic planning; Deny, the option that
  keeps the plan as it is, excludes the proposal from accepted scope while preserving the recorded decision. A disposition is not a research-agent inference or a Plan Compile receipt.
- Deny with changes requires and preserves the user’s exact change text. Existing clarification/immutable Planning
  Amendment, dependency invalidation and PRD successor rules process its impact; neither original nor changed proposal
  is silently approved, and the settled original is not re-asked as a pending decision.
- Ask a question retains the same pending item and correlates the agent/research answer before re-presentation.
  Submission of this question round does not count as a settled planning decision; the agent cannot answer the approval
  choice for the user.
- Resume, reload, dismissal and questionnaire expiration consume durable dispositions and preserve pending state.
  Settled items are not asked again, and missing/unavailable readback cannot be represented as an empty undecided
  packet or a successful disposition.
- An answer recorded through Accept all suggested answers (PWIZ-133) is consumed exactly as the same response given on
  its card. A card that was not asked is never consumed as a disposition and never enters authorized scope; PWIZ-010
  says how the pack carries it.
- Within this decision packet, only approved proposals enter authorized feature scope for topic conversion and final
  integration under existing readiness and currentness gates. Feature Approve does not invoke Approve And Build,
  freeze ApprovedPlanPack, create PlanCompileRun, or bypass PWIZ-010/PWIZ-014. The user still separately approves
  the final reviewed plan through that existing path.
- Questionnaire lifecycle command candidates consume UCC-161/UIW-022/WM-053 without a new approve/deny command family.
  Missing registration/handler/receipt wiring stays unavailable; static Plans do not establish native execution.
- If a changed proposal needs a new decision, preserve the owner-defined amends_decision_item_id linkage to the
  settled original rather than resetting or silently reusing its disposition. Changes to packet presentation alone
  do not recreate settled items.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- Future research decision review integration, replay and accessible presentation receipts; not_run
risk_class: research_decision_review_or_execution_authority_drift
reasoning_tier: high
context_scope: dl036_research_decision_review
implementation_surfaces:
- Plans/Planning_Wizard.md
node_compile_hint:
  mode: accepted_planning_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-036
- Plans/Decision_Log.md#DL-2624
- Plans/Planning_Wizard.md#PWIZ-133
- Plans/ledgers/v2/pldg-20260909-001-research-decision-review/records/design_atoms.jsonl:atom-0003
- Plans/ledgers/v2/pldg-20260909-001-research-decision-review/source_shards/decision_authority_20260909.md
preserved_exact_tokens:
- Approve
- Deny
- Deny with changes
- Ask a question
- Approve And Build
negative_constraints:
- No agent answers on the user’s behalf, dismissal auto-submit, automatic approval/denial or mutation of an immutable
  approved PRD is permitted.
- No peer questionnaire lifecycle, decision-disposition storage owner or new planning mode is introduced.
- No implementation, WorkNodes, NodeSeeds or governance seal is created by this PlanUnit.
```

## Bounded Seal Acceptance Addendum - 2026-09-17

This addendum records when a sealed plan is accepted, under `Plans/Decision_Log.md#DL-066`. It
amends the audit and repair loops that `PWIZ-006` and `PWIZ-011` own; it changes no validator,
creates no WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files or
production build tasks, and it seals nothing by itself.

A seal is accepted when four things have happened, in order, and not before. The deterministic
checks pass. One scoped review runs, reading the rows the work under review touched together with
the canon needed to judge them, rather than the whole document. One bounded repair round addresses
that review's blocking findings -- the findings carrying `repair_required: true` and
`finding_level: blocker` -- and the repaired plan is sealed again. A re-review limited to the
affected rows, meaning the rows the repair changed and the rows it was supposed to change, finds no
blocking finding.

The repair round is one round. It works from the findings the review that preceded it produced; a
finding raised later belongs to a later review rather than to this one. The affected-rows re-review
exists to catch a repair that did not repair, or that broke something beside what it fixed. It is
not a fresh reading of the plan and it is not an opportunity to open a new subject.

Reviews do not converge, which is why the bound exists. On one arm of the Jev pilot's two-arm trial
a second fresh reviewer raised new should-fix items after the first reviewer's findings had already
been repaired; the repairs were real and so were the new items. The first reviewed seal on the new
harness found four defects, one introduced by the work under review and three already present before
it. A loop that ends when a reviewer stops finding things ends when the reviewers run out, not when
the plan is right.

Findings still standing at acceptance are recorded as open questions on the plan, each carrying its
severity and the citations the reviewer gave it. An open question does not block acceptance. It
stays visible, anyone may pick it up, and a later review that reads the same material and calls it
blocking makes it blocking from that point, which sends the plan round again. Nothing is closed by
being ignored, and no remaining finding is left off the plan.

`PASS_WITH_WARNINGS` remains terminal on the same footing it already had: the findings that make a
cycle `PASS_WITH_WARNINGS` rather than `PASS` are exactly the ones that become recorded open
questions. What this addendum changes is that acceptance no longer waits for a cycle that returns
`PASS`.

### PWIZ-028 - Bounded Acceptance Of A Sealed Plan

```yaml
plan_unit_id: PWIZ-028
unit_type: constraint
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Acceptance of a plan seal is bounded. A seal is accepted when the deterministic checks pass, one
  scoped review has run, one bounded repair round has addressed that review's blocking findings with
  a further seal, and a re-review limited to the affected rows finds no blocking finding. A scoped
  review reads the rows the work under review touched together with the canon needed to judge them,
  not the whole document. A bounded repair round is one round, working from the findings the
  preceding review produced; a finding raised later belongs to a later review. The affected-rows
  re-review covers the rows the repair changed and the rows it was supposed to change, and exists to
  catch a repair that did not repair or that broke something beside what it fixed; it is neither a
  fresh reading of the plan nor an opening for a new subject. Blocking findings are the findings
  carrying repair_required true and finding_level blocker. Findings that remain after the
  affected-rows re-review are recorded as open questions on the plan, each with its severity and its
  citations, and do not block acceptance unless a later review raises one of them to blocking, which
  sends the plan round again. Acceptance never requires a review that returns no findings, never
  proceeds on a review whose blocking findings were not repaired and re-reviewed, and never omits a
  remaining finding from the plan.

  A small plan goes this way once. A plan starts this way when its input lists at most ten requirements: the
  numbered Functional Requirements of the Approved PRD Pack, FR-001 and so on (Plans/PRD_Builder.md#PRDB-004), or
  the requirement_refs of a normalized requirements pack or of an Assistant Chat seed (PWIZ-001). Every other plan
  starts on the ordinary path and stays there, also one whose list is empty, because then nobody counted.

  One planning agent writes all topics of a small plan in one conversation and converts them itself. The
  deterministic checks run over the whole plan, one Auditor that wrote none of it reads it, one repair round
  answers its blocking findings, and one re-review covers the affected rows. That pass is the topic audit of
  PWIZ-006, the integration of PWIZ-007 and the final audit of PWIZ-011 in one. A contract whose PWIZ-111 referee has
  to be written as code is read by a second Auditor in the same review, before the one repair. On the ordinary path
  two readers see it as well. This second Auditor belongs to the review; the referee check itself needs none, as
  PWIZ-111 says. The user gets the same questions and gives the same approvals.

  A small plan stays on this way to its end, whatever its number of PlanUnits. It leaves only when an accepted change
  brings its eleventh requirement, or when the re-review still finds a blocking finding, and goes on along the
  ordinary path with everything written so far. A program counts the requirements.
gui_related: false
gui_classification_reason: Seal acceptance and review bounding are planning governance timing, not visual presentation.
split_recommended: false
depends_on: [PWIZ-006, PWIZ-007, PWIZ-011]
unblocks: []
acceptance_criteria:
  - A seal is accepted only after the deterministic checks pass, one scoped review has run, one bounded repair round has addressed that review's blocking findings with a further seal, and an affected-rows re-review finds no blocking finding.
  - The scoped review reads the rows the work under review touched plus the canon needed to judge them, and no reviewer is required to read the whole document to produce it.
  - The repair round is one round, and a finding raised after it is carried to a later review rather than folded into it.
  - The affected-rows re-review covers the rows the repair changed and the rows it was supposed to change, and raises no new subject.
  - Every finding remaining after the affected-rows re-review appears on the plan as an open question carrying its severity and its citations.
  - A recorded open question does not block acceptance, and a later review may raise it to blocking, which returns the plan to the loop.
  - "An Approved PRD Pack lists ten Functional Requirements: its plan starts the short way. With eleven it takes the ordinary path from its first topic on. Wrong: one planning agent begins the plan of a large product, and somebody counts later."
  - "A small plan is written by one planning agent, read once by an Auditor that wrote none of it, repaired once and re-reviewed once. With eleven requirements each topic has its fresh agent and the final audit its specialists. Wrong: the final audit of a small plan is refused, because no specialists ran."
  - "Ten requirements become fourteen PlanUnits, with a setup unit and two driver units: the plan stays on the short way. The user adds an eleventh requirement while it is written: it goes on along the ordinary path, and nothing written is lost. Wrong: the eleventh PlanUnit ends the short way."
  - "Two visitors can book the last free place at the same moment, so the referee of that contract is code: two Auditors read it in the one review, and the plan stays on the short way. A contact form whose referee is two tables has one Auditor. Wrong: the booking has one Auditor as well."
  - "An Assistant Chat seed lists three requirements: its plan starts the short way. A seed with an empty list takes the ordinary path. Wrong: the empty list counts as zero, and so as at most ten."
  - "The re-review of a small plan still finds a blocking finding: the plan goes on along the ordinary path. After a clean re-review it is accepted. Wrong: the plan stands still, or gets a second repair on the short way."
  - "A small plan asks before the same risky choices as a big one and waits for the same Approve And Build. Wrong: a question is left out because the plan is short."
  - No acceptance waits for a review that returns no findings, and no acceptance proceeds on a review whose blocking findings were not repaired and re-reviewed.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - "python3 scripts/pm-audit-closure.py validate --audit-dir Plans/.audits/<audit_id> --require-closure-matrix"
  - Manual review of the seal record, the scoped review, the repair round and the affected-rows re-review against this unit.
risk_class: unbounded_review_loop_or_suppressed_finding
reasoning_tier: high
context_scope: repo_governance
implementation_surfaces:
  - Plans/Planning_Wizard.md
  - Plans/bootstrap/Bootstrap_Planning_Workflow.md
  - Plans/Decision_Log.md
node_compile_hint:
  mode: seal_acceptance_bound
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/Decision_Log.md#DL-066
  - Plans/Planning_Wizard.md#PWIZ-006
  - Plans/Planning_Wizard.md#PWIZ-011
  - 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card plan-rules (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--plan-rules.json), rule 3: a small plan takes a short road, written by one planner, checked by one reader and repaired once.'
  - 'First reading of change C, 2026-12-24, rulings of the program lead (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/change-c/read-1/RULINGS-1.md): the number of requirements alone decides, from start to end'
preserved_exact_tokens:
  - deterministic checks
  - scoped review
  - bounded repair round
  - affected rows
  - open questions
  - blocking finding
  - repair_required
  - finding_level
negative_constraints:
  - Do not accept a seal on a review whose blocking findings were not repaired and re-reviewed.
  - Do not withhold a recorded open question from the plan.
  - Do not require a review that returns no findings before a seal may be accepted.
  - Do not widen the affected-rows re-review into a fresh review of the whole plan.
  - Do not fold a finding raised after the repair round into that round instead of carrying it to a later review.
owner_hints:
  - Plans/Planning_Wizard.md
  - Plans/bootstrap/Bootstrap_Planning_Workflow.md
  - Plans/Decision_Log.md
```

ContractRef: ContractName:Plans/Planning_Wizard.md, ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Planning_Wizard.md#PWIZ-001, ContractName:Plans/Planning_Wizard.md#PWIZ-111, ContractName:Plans/PRD_Builder.md#PRDB-004

## Files reached through another Puppet Master addendum - 2026-09-25

This addendum closes a gap Jared asked to have fixed on 2026-09-25. It extends `PWIZ-024`'s source and storage
routes to the case where the device that holds the files already runs Puppet Master: a NAS or home server set up
earlier, reached again from a new computer. The setup plan could only say `local`, `mounted` or `ssh` for such a
folder, so a draft that was made by pairing with that Puppet Master had to call itself an SSH connection. It changes no
Server, pairing, trust or Project owner, and creates no command.

Open a folder here, Restore a backup and a network Storage choice may each point at a device that runs Puppet Master.
The files are then reached through that Puppet Master, by the same Server-owned pairing every other device uses:
`cmd.client.pair.start` by approval from a device that already uses it, by the code it shows, or by its QR, on the
device's verified identity, with approve, reject and cancel as the owner's distinct transitions (`SRV-004`). The
identity picture and words are shown before pairing starts. Onboarding never completes the pairing by itself; that
the device answered, or that its identity matched a known one, never stands in for the approval.

The draft records `puppet_master` in whichever of `project_transport`, `backup_transport` or `storage_transport` the
folder serves, with a non-secret reference to the device and path, and binds the pairing result in
`source_access_authorization_refs`. It is never recorded as `ssh`, and no SSH key is added to the device for it. A
person who would rather use SSH with that device may choose it; that route is then an ordinary SSH connection with a
key, recorded as `ssh`.

The paired device stays a Source Location, a backup source or a storage location. It does not become the Connected
Server, the Project Home Server or the Execution Host (`SRV-006`), and the pairing leaves `server_mode`, `server_ref`,
`connection_pairing` and `remote_mode` as they were. Before Review the pairing is individually consented
selected-source authentication: it allows read-only browsing and validation of the chosen folder or backup and nothing
else. Creating a folder there, writing to it and registering the Project wait for the reviewed commit, as they do for
every other transport.

### PWIZ-029 - Files reached through another Puppet Master

```yaml
plan_unit_id: PWIZ-029
unit_type: integration_contract
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'When the device holding a Project''s existing folder, its backup, or its chosen network storage
  already runs Puppet Master, Product Onboarding reaches those files through that Puppet Master by Server-owned
  pairing, not by an SSH key. The device''s verified identity is shown first; cmd.client.pair.start then starts
  pairing by approval from a device that already uses it, by code, or by QR, and approve, reject and cancel
  remain the Server owner''s distinct transitions. Onboarding never completes the pairing itself, and reachability
  or a matching identity never replaces the approval. The setup draft records puppet_master in project_transport,
  backup_transport or storage_transport for the purpose the folder serves, with a non-secret device-and-path
  reference, and binds the pairing result in source_access_authorization_refs; it is never recorded as ssh
  and no SSH key is installed for it. A person may still choose SSH for that device, which is then an ordinary
  ssh connection with a key. The paired device remains a Source Location, backup source or storage location
  and never becomes the Connected Server, Project Home Server or Execution Host; server_mode, server_ref, connection_pairing
  and remote_mode are unchanged by it. Before Review the pairing is individually consented selected-source
  authentication limited to read-only browsing and validation of the chosen folder or backup; folder creation,
  writes and Project registration wait for the reviewed commit. QA2 follow-up N1, integration 6609384fd0; DL-258:
  A protected SSH key passphrase unlock belongs to that exact selected key; changing keys requires that key’s
  own owner-proven access and never inherits another key’s unlock.
  Paired Computer, SSH, SMB/NFS and mounted acquisition all consume the same read-only SCS-025 inspection and explicit source locator; inspection cannot manufacture trust, mount identity or hosted binding. Existing history wins the backend selection. A verified mounted source registers as mounted_existing; ordinary Git/JJ copies keep git_clone/jujutsu_clone with acquisition provenance.
  SSH remains a separate selected transport. Its protected host-trust and public-key-install actions are exactly cmd.server.ssh.trust and cmd.server.ssh.public_key.install under SRV-018/RAS-017, each with preview|apply and human-only apply on the initiating active Client. Only the Server owner writes known-host trust or authorized_keys for the exact observed host/port/key and remote account. Changed host keys block until a fresh explicit replacement preview compares both fingerprints and the person approves; weak-key eligibility is checked before reuse and public-key-only installation preserves entries under observed authorized_keys CAS with readback/reconciliation. A selected key never inherits another key unlock. These operations do not pair a Client, claim/provision a Server, register a Project or expose SSH over public ingress; the PM transport still uses its distinct Server pairing. No private key/password/passphrase enters the setup draft, request, result or log. Missing native owner proof remains handler_unavailable with expected_event_types=[]; neither cmd.project.ssh.* nor cmd.ssh_connection.* is an alias.'
gui_related: true
gui_classification_reason: The identity check, the approval, code and QR choices, the waiting and expired states, the
  Use SSH instead choice, and the Review line naming the paired device are visible onboarding steps.
split_recommended: false
depends_on: [PWIZ-024, SRV-004, SRV-006]
unblocks: []
acceptance_criteria:
- A folder, backup or storage location on a device that runs Puppet Master is reached by pairing through cmd.client.pair.start
  with approval, code or QR, never by an automatic pairing and never by an SSH key install.
- The device's identity picture and words are shown before pairing starts, and pairing does not finish until
  the owner reports approval.
- An expired code offers a new code, and a rejected or cancelled pairing returns to the choice of method with
  nothing recorded.
- The draft records puppet_master in the matching transport with a non-secret reference and binds the pairing
  result in source_access_authorization_refs; a draft with puppet_master and no pairing result is rejected.
- Choosing SSH for such a device records ssh with a key and no pairing.
- The pairing leaves server_mode, server_ref, connection_pairing and remote_mode unchanged, and the device
  is never shown as the Connected Server, Project Home Server or Execution Host.
- Before Review nothing is written to the device; only read-only browsing and validation of the chosen folder
  or backup run.
- 'QA2 follow-up N1, integration 6609384fd0; DL-258: A protected SSH key passphrase unlock belongs to that
  exact selected key; changing keys requires that key’s own owner-proven access and never inherits another
  key’s unlock.'
validation_surfaces:
  - Plans/product_onboarding_contracts.schema.json
  - Plans/product_onboarding_contract_fixtures.json
  - python3 scripts/pm-new-contracts-verify.py
  - python3 scripts/pm-onboarding-contracts.py --check
risk_class: onboarding_hidden_route_or_pre_review_side_effect
reasoning_tier: high
context_scope: onboarding_setup_plan_semantics
implementation_surfaces:
  - Plans/Planning_Wizard.md
  - Plans/product_onboarding_contracts.schema.json
  - Plans/storage_value_registry.json
  - future Product Onboarding native controller
node_compile_hint:
  mode: onboarding_setup_plan_projection_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- user-instruction:2026-09-25-files-through-another-puppet-master
- Plans/Planning_Wizard.md#PWIZ-024
- Plans/Server_System.md#SRV-004
- Plans/Server_System.md#SRV-006
- Concepts/onboarding/opus-5.5/AUDIT.md
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
- 'Plans/Server_System.md#SRV-018; Plans/Remote_Access_System.md#RAS-017; A interface freeze pm-mail 1103211659-9a77 (2026-11-03)'
preserved_exact_tokens:
- puppet_master
- cmd.client.pair.start
- source_access_authorization_refs
- Source Location
- cmd.server.ssh.trust
- cmd.server.ssh.public_key.install
- expected_event_types=[]
- handler_unavailable
negative_constraints:
  - Do not pair with a Puppet Master on a device without approval, code or QR.
  - Do not record a folder reached through another Puppet Master as ssh or as an SSH key install.
  - Do not make the paired device the Connected Server, Project Home Server or Execution Host.
  - Do not write to the paired device before the reviewed commit.
owner_hints:
  - Plans/Planning_Wizard.md
  - Plans/Server_System.md
```

ContractRef: ContractName:Plans/Planning_Wizard.md, ContractName:Plans/Server_System.md

## DL-180 — The Tour's Workspace Chapter Teaches Panels (2026-10-09)

This addendum compiles the Guided Tour item of `Plans/Decision_Log.md#DL-180`. It amends PWIZ-023, whose
workspace practice asked the learner to move or dock the chat; that step retires, and the workspace chapter
teaches the panels instead.

Amended 2026-10-10 (DL-186): the old Home widgets leave Home, so the chapter's widget step now teaches a Usage widget,
Upcoming resets, on the Home dashboard board, and the tour's snapshots cover that board's widgets (PWIZ-035).

### PWIZ-035 - The Tour's Workspace Chapter Teaches Panels

```yaml
plan_unit_id: PWIZ-035
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The Guided Tour's workspace chapter teaches the panels. The published tour has 18 steps and becomes 20:
  move_or_dock_chat retires, and workspace_orientation stays, with the panels centre as its spotlight and copy
  saying the chat stays on the right and moves only by popping out. Three action steps follow it in this order,
  each finished by what the panels report, never by a timer: open_from_plus opens a tab from a panel's "+" menu,
  open_file_from_rail opens a file from the left rail into a panel, and split_by_drag drags a tab to a panel
  edge (the tab menu's Split right / Split down also counts). widget_action stays and first shows the Home
  dashboard tab. Each step runs the owner command: open_from_plus runs cmd.panel_tab.open, open_file_from_rail
  runs cmd.file.open with placement, split_by_drag runs cmd.panel_tab.move with an edge split, and widget_action
  runs cmd.widget.add addressed to a dashboard board; Show Me runs the same owner command. Amended 2026-10-10
  (DL-186, Jared's answers P1 and P10): the old Home widgets are gone from Home, and with them the step's
  Approval queue practice; widget_action now teaches a Usage widget, Upcoming resets (`ov-resets`). It reveals
  `dashboard:home`, and the learner adds Upcoming resets to the Home board from the tab's Add widget, then drags
  it up to where they can glance at it. Home's default set already holds Upcoming resets, so the step first
  takes it off the Home board (cmd.widget.remove) as part of the tour's captured practice layout, then teaches
  adding it; Back, Skip and Finish restore the captured layout quietly (DL-153), Upcoming resets back on the
  Home board where it was, unless Finish's explicit Keep keeps the demonstrated layout (amended 2026-10-10, lead
  ruling; it read: When the Home board already shows Upcoming resets, the step first takes it off the board
  (cmd.widget.remove) so that it can be added). The step is finished only when, since it began, the Home board
  reports an accepted cmd.widget.add of `ov-resets` with room `home`, followed by an accepted cmd.widget.move or
  cmd.widget.resize of that widget there; the tour contract's `predicate:workspace:widget-added` names that
  whole condition, the add followed by the move or resize, never the add alone. Show Me adds it and moves it to
  the top of the board through the same board commands. Every widget command of the step names the Home board in
  its existing room field (Plans/Widget_System.md#WS-030). Saved positions follow the lead ruling of 2026-10-10:
  a position naming a retired step resumes at the first step of that step's chapter (move_or_dock_chat resumes
  at workspace_orientation); finished ids of retired steps are dropped; a position saved under another step
  order resumes at its own step by id; only a position whose chapter is gone starts fresh with the notice; the
  restore stays quiet (DL-153). Back puts the panels back as they were when the step began; Skip and Finish
  restore the captured v2 layout. Amended 2026-10-10 (DL-186): the Home board's widgets live in that board's own
  per-project key, outside the v2 record (WS-030), so the tour's snapshots take the Home board's widgets with
  the panels through the board owner's own snapshot, per project, and Back, Skip and Finish put the board back
  as well, unless Finish keeps the demonstrated layout. Every saved tour position is stamped with its step id
  and the signature of the step order under which it was saved. The workspace chapter has 4 action steps rather
  than 2, within the 20-step tour rather than 18. Show Me resolves F3-630's current split zones and
  complete-layout fit rule, then aims at a ready split target clear of Join and outer docks. In the source's
  1920 × 1080 Home layout with the rail open and chat about 600 px, the documents panel is 511 × 598 px against
  a 280 × 120 px editor minimum, the earlier local-half rule offered only Split down there; after the 2026-10-14
  room-fit amendment the ready target decides the direction and the copy names that target. The widget action
  opens dashboard:home and waits at most 1500 ms, checking each frame, for its Home board before it uses Add
  widget in the tab's header row; the file step waits at most 900 ms for a file row. The tour's estimate is 5
  minutes: measured 4.8 minutes at 200 words a minute, with 16 actions; Planning has 7 actions (44 %) and 49 %
  of the time, and the workspace chapter has 5 actions (the widget step counts two), never a completion
  deadline. The plus step completes only after the menu is used and a tab is opened or a new tab id appears; the
  file step requires an editor tab created since the step began; the drag step requires an applied
  cmd.panel_tab.move with a split and increased panel count, with the menu alternative above retained. Back and
  Skip/Finish use their respective restore paths. A legacy checkpoint from before the panels that has no
  step-order stamp is read against the published 18-step order, then follows the same saved-id and
  retired-chapter resume rules; only when its step and chapter are both gone does it start fresh with the
  notice.
  Amended 2026-10-17 (DL-228): the planning chapter has review_parts after review: the spotlight settles on
  each part of the Live Plan in turn (outcomes, decisions, assumptions, the open choice) with a one-line
  caption on the tour's own clock, so Pause and Reduced Motion hold it, then opens onto the whole plan; Next
  waits until the parts have been read. With move_or_dock_chat retired that keeps the tour at 20 steps
  (Plans/guided_tour_contracts.schema.json). While the learner carries a tab during split_by_drag, the tour
  steps back: its scrim thins, its callout fades and the spotlight opens onto the whole panels centre so the
  drop zones read, and all return on release. In narrow windows the tour bar wraps and drops no control, Open
  Planning is reached through the pages menu when the page strip folds, the split step names the edge that
  fits from its ready target, and in the narrowest windows the planning chapter tucks the chat away through
  the chat's own command and brings it back. Back, Skip and Finish put the captured layout back with one
  cmd.workspace_layout.restore (UCC-200) whose snapshot carries the dashboard boards it held, as a saved named
  layout carries them (SP-330), so the Home board returns with the panels in one command; no separate
  board-restore command is minted, and the concept's removal of added widgets is lineage.
  The published Project-bound Tour keeps its accepted chapter/step semantics. A no-project tour binds application layout and chat-owner snapshots; Project-required planning practice remains gated until explicit selection/conversion to a real Project, and an unexecuted gated step is never reported completed. Finish/Skip restores that actual scope and lands in the No project chat where applicable, without a fake practice Project or overwriting Project boards.
gui_related: true
gui_classification_reason: Defines the workspace chapter's steps, copy, owner commands, completion observation, and saved-position and restore rules.
split_recommended: false
depends_on: [DL-180, DL-186, PWIZ-023, WS-030]
unblocks: []
acceptance_criteria:
  - The tour has 20 steps; move_or_dock_chat is retired, and workspace_orientation is followed in this order by open_from_plus, open_file_from_rail and split_by_drag before widget_action.
  - workspace_orientation spotlights the panels centre, and its copy says the chat stays on the right and moves only by popping out.
  - open_from_plus opens a tab from a panel's "+" menu through cmd.panel_tab.open, open_file_from_rail opens a file from the left rail into a panel through cmd.file.open with placement, and split_by_drag drags a tab to a panel edge through cmd.panel_tab.move with an edge split; the tab menu's Split right / Split down also completes split_by_drag.
  - Each action step is finished by what the panels report, never by a timer, and Show Me runs the same owner command.
  - widget_action stays, first shows the Home dashboard tab, and runs cmd.widget.add addressed to a dashboard board.
  - "Amended 2026-10-10 (DL-186): widget_action teaches Upcoming resets (ov-resets) on the Home board; because Home's default set already holds it, the step first removes it (cmd.widget.remove) as part of the tour's captured practice layout, and Back, Skip and Finish restore that layout quietly (amended 2026-10-10, lead ruling; it read: when the board already shows it the step first removes it); the step finishes only on an accepted cmd.widget.add of ov-resets with room home followed by an accepted cmd.widget.move or cmd.widget.resize of it, never on a timer, and predicate:workspace:widget-added is that whole condition; Show Me uses the same board commands; no old Home widget or Approval queue practice remains."
  - "Amended 2026-10-10 (DL-186): Back, Skip and Finish put the Home board's widgets back with the panels through the board owner's snapshot, per project, unless Finish keeps the demonstrated layout."
  - A saved position naming a retired step resumes at the first step of that step's chapter (move_or_dock_chat resumes at workspace_orientation); finished ids of retired steps are dropped; a position saved under another step order resumes at its own step by id; only a position whose chapter is gone starts fresh with the notice; the restore stays quiet (DL-153).
  - Back puts the panels back as they were when the step began, and Skip and Finish restore the captured v2 layout.
  - "Every saved position carries its step id and step-order signature, and resumes by the saved-id and retired-step rules above."
validation_surfaces:
  - Plans/guided_tour_contracts.schema.json
  - Plans/guided_tour_contract_fixtures.json
  - python3 scripts/pm-new-contracts-verify.py
risk_class: home_panels_terminal_redesign_drift
reasoning_tier: high
context_scope: home_panels_terminal
implementation_surfaces:
  - Plans/Planning_Wizard.md
  - Plans/guided_tour_contracts.schema.json
  - Plans/guided_tour_contract_fixtures.json
node_compile_hint:
  mode: guided_tour_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/panels-NUMBERS-6026fa8432.md,
  SHA-256 27ddd358f2c98848e424d7802e753435e09568a9555330884a84c725a844f2c7 (concept lineage only)
- Plans/Decision_Log.md#DL-180
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/panels-52-tour-8571666731.js
  (SHA-256 433ca7b6d0146c8cb438373c5ebb26df847ad51ef51588d8e80c0484688280c9; concept lineage only)
- Plans/Decision_Log.md#DL-186
- 'Concepts/home-redesign/src/panels/js/52-tour.js at 339203bd76 on concept/home-panels-20261009, SHA-256 456375285dbe1462e78167c21be04bf6a9b37e13fba17fc54ce9725566cf8afd
  (the widget step as built: Upcoming resets, its done rule and Show Me; concept lineage only)'
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/followup/D10-DESIGN-per-instance-boards.md,
  SHA-256 927d0ed893c513f2f20efa3ff678f19ba785ac43cf84d690412038daa5d41796 (section 5, option B; design lineage
  only)
- /mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/small-round/panels-NUMBERS-51c316e18b.md,
  SHA-256 a9c42b88e5cb50706ff1716a254cb68e026a538bb7a0c840905779a9a482cff2 (small-round concept lineage only)
- /mnt/Cursor/share/puppet-master/2026-10-13-panel-dnd-resize/NOTES.md, SHA-256 03a80f0dea3235ea637149bbec63626c4a4be8521078f9dd601f2b691f03d2d6
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens:
  - move_or_dock_chat
  - workspace_orientation
  - open_from_plus
  - open_file_from_rail
  - split_by_drag
  - widget_action
  - cmd.panel_tab.open
  - cmd.file.open
  - cmd.panel_tab.move
  - cmd.widget.add
  - Split right / Split down
  - ov-resets
  - Upcoming resets
  - cmd.widget.remove
  - predicate:workspace:widget-added
negative_constraints:
  - Do not finish an action step by a timer; only what the panels report finishes it.
  - Do not ask the learner to move or dock the chat.
  - Do not start a saved position fresh while its chapter still exists.
  - Do not keep the demonstrated layout without an explicit Keep selection.
  - Do not teach an old Home widget or the Approval queue in the widget step, or finish it before the board reports the add and the move or resize.
stale_retired_dispositions:
- 'Amended 2026-10-10 (R35, panels NUMBERS 6026fa8432): Adds workspace action census, split demonstration geometry
  and bounded reveal waits.'
- 'Amended 2026-10-10 (R35, panels NUMBERS 6026fa8432): Stamps saved positions with step id and step-order signature.'
- 'Amended 2026-10-10 (DL-186): widget_action teaches Upcoming resets on the Home board (add, then move or resize),
  and the tour''s snapshots and restores cover the Home board''s widgets; the old Home widgets and the Approval queue
  practice are gone.'
- 'Amended 2026-10-10 (DL-186): the tour contract''s predicate:workspace:widget-added keeps its name and now means
  the add followed by a move or resize.'
- 'Amended 2026-10-10 (lead ruling): Home''s default set already holds Upcoming resets, so the widget step always
  first takes it off the Home board as part of the captured practice layout, and Back, Skip and Finish restore that
  layout quietly (DL-153).'
- 'Amended 2026-10-11 (wave 2, panels NUMBERS 51c316e18b): The tour estimate is the measured 5 minutes and its widget
  step waits for the Home board.'
- 'Amended 2026-10-11 (wave 2, panels NUMBERS 51c316e18b): Legacy unstamped tour checkpoints are interpreted against
  the earlier 18-step order.'
- 'Amended 2026-10-14: The tour consumes the current split target/fit rule, not fixed pixel coordinates or the retired
  local-half refusal.'
owner_hints:
  - Plans/Planning_Wizard.md
  - Plans/guided_tour_contracts.schema.json
  - Plans/guided_tour_contract_fixtures.json
```

ContractRef: ContractName:Plans/Planning_Wizard.md, ContractName:Plans/guided_tour_contracts.schema.json


### PWIZ-036 - The Chat Port Keeps The Accepted Tour Until Its Redo

```yaml
plan_unit_id: PWIZ-036
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'The chat port preserves the accepted Guided Tour and the later redo Jared decided in DL-230 (DL-232).
  The tour is redone after both the chat port and the Planning Wizard redesign; this port alone does not replace its
  chapters, phase vocabulary, saved checkpoints, actions or completion predicates. PWIZ-023 and PWIZ-035 remain the tour
  owners. During that existing tour the hosted chat surface is hidden and the tour''s accepted teaching surface remains
  available; two chat surfaces never appear together. A later redo binds stable chat actions and saved thread/persona/ELI5
  basis through the then-current chat owner, preserving quiet restoration and exact-message same-answer explanation without
  rewriting an earlier reply. The accepted tour remains isolated from the hosted conversation until its owner-approved
  redo. This does not revise its chapter or saved-checkpoint contract. Amended 2026-10-29 (O10/O11; PM7): Ready’s Pip
  hands strings to the existing first Tour callout. Leave Tour steps/characters unchanged until the Planning Wizard redo;
  base Tour has no character, NieR keeps Pod 042. No Pip Tour work in this build. Amended DL-260, Jared 2026-10-31: only
  real product behavior remains an implementation requirement.
  N15 changes only the applicable scope and terminal landing when no Project exists, as specified by PWIZ-022/035/037; it does not perform the unrelated Tour redo or restore two simultaneous chat surfaces.'
gui_related: true
gui_classification_reason: Keeps the visible Guided Tour teaching surface and the hosted chat mutually exclusive until the accepted redo.
split_recommended: false
depends_on: [DL-232, DL-230, PWIZ-023, PWIZ-035]
unblocks: []
acceptance_criteria:
  - "The existing accepted tour completes while the hosted chat is hidden; ending it restores the hosted surface."
  - "No checkpoint schema or phase is changed just to imitate legacy chat selectors."
validation_surfaces:
  - "python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: hosted_chat_owner_drift
reasoning_tier: high
context_scope: chat56_pmconcept7_port
implementation_surfaces:
  - "Plans/Planning_Wizard.md"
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
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md (accepted cards P1-P12, S1-S16, N15/N25 and
  Y1/O1-O3 as applicable)
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
preserved_exact_tokens: []
negative_constraints:
  - "Do not mark the tour redo complete before the Planning Wizard redesign."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
  - "Plans/Planning_Wizard.md"
```

ContractRef: ContractName:Plans/FinalGUISpec.md#F3-521, ContractName:Plans/assistant-chat-design.md#ACD-504, ContractName:Plans/Decision_Log.md#DL-230


Q22 appearance amendment (Jared, 2026-10-30; Plans/Decision_Log.md#DL-257): current appearance contracts use five ordered families and ten variants. Earlier override-only or eight-theme evidence is historical, not current acceptance. Settings_System SSYS-043 owns the retired-key migration and retained NieR Adjust rows.


## Projects refresh accepted owner addendum (2026-11-03)

### PWIZ-037 - Shared New Project re-entry presentation

```yaml
plan_unit_id: PWIZ-037
unit_type: integration_contract
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: |-
  New Project is a launcher plus one guided page and live Review over PJCT-009, shared with Product Onboarding and conversion-to-new. The launcher recognizes a pasted online URL, folder or computer/address as a suggested way, never an authority or identity proof. Six equal entry ways are new, folder, online, computer/NAS, restore and from-chat. They map to existing new/existing_local/existing_online/restore intents; from-chat consumes the chat conversion engine and computer/NAS is a source transport, not a new backend or arbitrary registration kind. P11 other-app import remains not here yet.

  Compute applicable sections from current answers and owner results, not a stored visited/completed boolean. New content asks Start with; existing content is inspected by SCS-025. Where work runs names the Computer/Server, while where files live names the actual local/Server/SSH/PM/SMB/NFS/mounted source and full destination path. Show available space and refused/missing/waiting status from current owner evidence, not a fabricated estimate. New folders default to code.execution.projects-folder for the selected Computer, a Computer-only execution_host-keyed path with factory value execution_host_home_relative Projects, resolved against that actual Host’s home (for example ~/Projects on Unix), never an install-folder or initiating-Client path; preserve interior name spaces and validate the actual destination filesystem/collision. Advanced may select another admitted work Host/Environment without making a Client the execution owner.

  Your usual settings follows SSYS-002/059. A chosen source Project copies its own_values, selected owner things and account IDs through SSYS-036/062; Advanced may select exact portable IDs and effective_values/Keep them fixed, with project_only_rows off by default. The eleven disjoint selector sets are Settings-owned and the visible kind is Notifications & limits. No copy runs when merely opening an existing Project, on Later or connect-only. One MA-074 readiness list reports ready_here, check_there, sign_in_there, key_needed, not_installed, expired or cannot_move on the destination Computer. No keys, CLI profiles, pairings, implicit install or invented account fallback travel.

  Git and Jujutsu are equal choices with the inspected backend authoritative. FileSafe uses its one default-on owner switch. A found online copy offers explicit Link it, Leave it unlinked or Make a new online copy; only current account/repository checks can bind. FGI-023 supplies per-service fields/private-most visibility and PJCT-010 owner commit/recovery. FGI-024 supplies GitHub/GHES contribution and the team-branch default/direct alternative. Starters and Saved setups are distinct under PJCT-011. README/ignore/licence online-copy choices have a single Advanced editor. Jujutsu format/permanence choices stay in Settings and setup only consumes their result. Backup asks the exact place before sign-in and the BRS-032 inclusion/policy preview; Standard uses the owner seed and Advanced counts, not More/Fewer presets.

  Review names the actual source, work Computer, full destination, current inspected history, copy exclusions/account readiness, fork or remote effects/privacy, backup choice and exactly what commit will do. Unknown values remain unchosen/pending. One named Create/Add/Copy/Restore action routes the exact root and current children. Later/Back/Edit follow current PM7 FO-22 valid history and fresh-Review rules. Creating observes actual owner receipts, with no invented percent or finished phase. Failure preserves retained recovery and exact Continue Setup/Open Repository/Delete Repository availability. Done lists only committed effects; optional backup/Kit/AI protection remains visibly incomplete until its owner settles. Closing never cancels or replays accepted work.

  Set up a project later offers scoped AI and optional Free Models setup on the named Computer, then a No project chat. Guided Tour finishes there without a fake Project; Project-bound chapters remain gated. Only Planning Wizard, PRD Builder and Orchestrator retain no-project workflow gates; Goals, Crew, Plan/Deep Plan and scheduled tasks/messages use their approved application owners. Conversion-to-new moves the chat last, after verified listing, under ACD-510/511 and its report/Undo.

  The account_resolution readiness list is recomputed when the work Computer changes. Explicit look/NieR choices remain excluded from copy. Almost ready, unusable-account and incomplete optional setup feedback retain the current PM7 no-celebration and owner-reason behavior.

  From a chat keeps Make a project from this chat and Move this chat into a project equally visible and uses the ACD-510/511 preview/report rather than another setup engine. Existing-Project conversion defaults to a separate Git work branch/worktree or Jujutsu change/bookmark plus the chosen folder; direct main is Advanced only. Review discloses settings/account/permission differences, missing Git identity, selected files and active work, and blocks unsaved target buffers or history grafting. The notice Needs a project. applies to actual Planning Wizard, PRD Builder and Orchestrator intake. A converted app Plan still needs its exact revision map and fresh Project handoff. On the N15 Later path, explicit Skip AI remains available alongside scoped AI/Free Models setup; skipping lands in No project without claiming provider readiness or creating a Project.

  When SSH is selected, the same guided page consumes cmd.server.ssh.trust and cmd.server.ssh.public_key.install from SRV-018/RAS-017 with exact SshHostTrustCommandRequestV1/SshHostTrustCommandResultV1 and SshPublicKeyInstallCommandRequestV1/SshPublicKeyInstallCommandResultV1 definitions in Plans/server_system_contracts.schema.json. The view shows the owner preview for the observed host/port/key and exact remote account/public-key ref and returns to the captured draft/route/focus after the human-only apply. A changed key, stale target/key generation, weak key, missing auth, uncertain install or absent native handler remains blocked/pending. Creation, YOLO and source inspection cannot click/forge protected trust or key installation. Puppet Master source pairing stays distinct; no concept SSH command is dispatched.

  Consume the final SRV-018 closed result/refusal branches literally: ssh_host_key_changed requires fresh explicit replacement preview and human approval, and effect_unknown remains pending reconciliation. Missing initiating caller returns caller_unavailable while the original operation/result remains discoverable; never retarget a late result to another Client or the current tab. Setup Cancel/Close/Undo cannot claim installed trust or a public entry was removed.
gui_related: true
gui_classification_reason: Defines visible setup, choice, status, recovery or exact return behavior.
depends_on:
- PJCT-009
- PJCT-010
- PJCT-011
- SCS-025
- FGI-023
- FGI-024
- BRS-032
unblocks: []
acceptance_criteria:
- All six entry ways map to exact owner routes and same draft/applicability/Review engine.
- Back/Edit service/source/Computer changes invalidate abandoned answers while preserving compatible choices; no
  old folder/repository returns to Review.
- Existing/unlinked/duplicate sources, names with spaces, inaccessible/low-space destination and all service variants
  remain truthful.
- No-project Later offers scoped AI setup or explicit Skip AI and lands in the correct chat; pending backup or provider work is never called ready.
- >-
  Both conversion entries remain visible; a default separate work branch/worktree or JJ change/bookmark never silently lands on main, grafts source history or overwrites unsaved buffers.
- >-
  Later with Skip AI reaches the app chat without Project reservation, Settings copy or a false Ready result.
- >-
  SSH prerequisites use the exact Server request/result and captured return context; changed fingerprints, stale key/target, weak keys, uncertain installs and missing handlers cannot be rendered trusted or installed.
validation_surfaces:
- Plans/product_onboarding_contracts.schema.json
- Plans/server_system_contracts.schema.json
- scripts/pm-projects-refresh-contracts.py
risk_class: identity_authority_or_false_completion
reasoning_tier: high
context_scope: projects_refresh_pwiz_037
implementation_surfaces:
- Plans/Planning_Wizard.md
- future existing owner handlers; handler_unavailable until native evidence
node_compile_hint:
  mode: static_owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#P1-P12; N15; S1/S9-S11; latest no-project
  rulings
- 'Jared, 2026-11-03 (verbatim): I approve the outstanding questions with their recommended settings.'
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-e
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/BUILD-SPEC-split-v2.md#18-and-21
- 'Jared, 2026-11-03 (verbatim): Those look good, except goals and crew should be allowed in no project.'
- 'Jared, 2026-11-03 (verbatim): Plan mode and scheduled tasks are also available in no project. It''s only planning
  wizard/prd builder/orchestrator that isn''t.'
- 'Jared (verbatim): when I say separate settings for different environments, that is what T3 calls the different
  computers, but it is where Puppet Master runs its work.'
- '/mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/plans-edit-requests/C-requests.md#C-E01'
- '/mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/plans-edit-requests/Fc-requests.md#Fc-E01'
- 'Plans/Server_System.md#SRV-018; Plans/Remote_Access_System.md#RAS-017; A interface freeze pm-mail 1103211659-9a77 (2026-11-03)'
- 'Plans/Server_System.md#SRV-018 exact command and data contract; A publication pm-mail 1103212607-5405'
preserved_exact_tokens:
- New Project
- FO-22
- code.execution.projects-folder
- execution_host
- ~/Projects
- own_values
- effective_values
- Keep them fixed
- project_only_rows
- Notifications & limits
- ready_here
- check_there
- sign_in_there
- key_needed
- not_installed
- expired
- cannot_move
- No project
- account_resolution
- Make a project from this chat
- Move this chat into a project
- Needs a project.
- Skip AI
- cmd.server.ssh.trust
- cmd.server.ssh.public_key.install
- SshHostTrustCommandRequestV1
- SshHostTrustCommandResultV1
- SshPublicKeyInstallCommandRequestV1
- SshPublicKeyInstallCommandResultV1
- ssh_host_key_changed
- effect_unknown
- caller_unavailable
negative_constraints:
- Do not add a concept JavaScript API, fixture account/host, demo default, second form engine or generic Project
  command to canon.
- Do not link from displayed origin, substitute backend, copy credentials or let a client-local path impersonate
  the work Computer.
- Do not treat a preview, dispatch acceptance, local timer or unknown phase as settled success.
owner_hints:
- Plans/Planning_Wizard.md
compatibility_only_notes:
- Existing exact historical Project requests/results/receipts remain readable under their original version; no in-place
  reinterpretation.
stale_retired_dispositions:
- Earlier pending decision labels are superseded by the approved packet; native implementation and governance certification
  remain unproved.
```

ContractRef: ContractName:Plans/Planning_Wizard.md#PWIZ-037, ContractName:Plans/Plan_Document_System.md#PDS-003

## Wizard status and blocked lifecycle owner addendum (DL-330, 2026-11-05)

Jared's answer of 2026-11-05 ("approve all") to closure question 2 makes this document the owner of `wizard_status` and of the wizard `attention_required` and `blocked` states, their transitions, the blocked record and the blocked clear rule. Retired `Plans/chain-wizard-flexibility.md` defined them in §2.2, §15.2 and the 2026-03-08/09 blocked-state addenda; those sections are now source lineage only. The semantics move here unchanged; only the names follow current canon (PRD Builder for the retired Requirements Doc Builder, and the Auditor validation loop for the retired fixed validation passes). `Plans/Decision_Policy.md` keeps the clarification-round limits (§6.5, DP-064) and the requirements-quality check (§6.4). `Plans/Contracts_V0.md` keeps the `wizard.blocked` / `wizard.unblocked` event payloads, `Plans/storage-plan.md` the durable storage binding, and `Plans/FinalGUISpec.md` the `wizard_attention_required` / `wizard_blocked` card presentation.

### PWIZ-038 - Wizard Status And Blocked Lifecycle

```yaml
plan_unit_id: PWIZ-038
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: 'Planning Wizard owns wizard_status, the wizard''s own lifecycle enum: setup (wizard instance and project setup are being prepared), requirements (requirements upload, PRD Builder, or canonical requirements merge is active), interview (adaptive interview phase is active), validating (Contract Unification and the Auditor validation loop are running), attention_required (the current clarification or review loop can still resolve the issue set), blocked (automatic progress cannot continue without new input, recovery, or replan), ready_to_execute (validated package is ready to launch execution), complete (wizard finished successfully), and cancelled (user cancelled). Builder bundle state, agent activity run state, and executor node status are separate state families and are not conflated with wizard_status.
  attention_required means the current clarification cycle can continue and answering the current questions may unblock progress; blocked means clarification rounds are exhausted or progress otherwise cannot continue automatically. A Debug investigation budget trip may surface as failed or attention_required depending on whether user recovery is meaningful, but its stop_reason_code stays investigation.budget_exhausted and carries budget_kind. When the requirements-quality check of Decision_Policy §6.4 ends with non-empty needs_user_clarification[], the wizard becomes attention_required: Proceed and Start Run are disabled and the step that triggered the issue shows a lock icon or warning badge. It returns to its normal state only when every needs_user_clarification[] entry is answered and the re-run with those answers injected produces verdict PASS with an empty needs_user_clarification[]. The wizard stays attention_required while the current clarification or review loop can still resolve the issue set, and escalates to blocked when clarification_round_count reaches the Decision_Policy §6.5 cap (DP-064, 3 cycles) without clearing the blocking issues, or when the next required action can no longer be completed inside the current flow (for example auth recovery, explicit user correction outside the inline form, or replan approval). The wizard UX distinguishes clarification still pending (attention_required), blocked on user correction, auth, approval, or integrity (blocked), and degraded but still usable draft structure before graph lock.
  In blocked, Proceed and Start Run stay disabled, the UI copy explains that repeated clarification attempts did not resolve the issue set, the latest canonical quality report is preserved, and requirements are not rewritten automatically without new explicit user input. Blocked persistence uses wizard_status = blocked with blocked_reason_code. A wizard blocked record persists wizard_id, wizard_step, blocked_reason_code, clarification_round_count, report_ref, resume_url?, decomposition_degraded, degradation_reason?, replan_generation?, and attempted_recovery_action_ids[]; wizard state also carries attention_required_reason and attention_required_report_path, the latest blocking requirements quality report. The legacy blocked field names is_blocked, blocked_info, blocked_state, and blocked_episode_ref are non-canonical aliases and are not introduced in new wizard state. A wizard leaves blocked only when materially new user input creates a new issue set, the external prerequisite named by blocked_reason_code is actually resolved, a new replan_generation begins for the wizard context, or the wizard is cancelled; reopening the same blocked wizard without one of those changes does not clear blocked and does not reset clarification_round_count. Wizard packets support both wizard_attention_required and wizard_blocked with the shared fields wizard_id, wizard_step, report_ref, resume_url, thread_id?, and status, so Dashboard, thread, and resume deep-link behavior works for both states.'
gui_related: true
gui_classification_reason: Defines user-visible wizard state behavior, including disabled Proceed and Start Run, step badges, blocked copy, and resume for both states.
split_recommended: false
depends_on:
- DP-064
unblocks: []
acceptance_criteria:
- wizard_status has exactly the nine values setup, requirements, interview, validating, attention_required, blocked, ready_to_execute, complete, and cancelled, and blocked is a canonical persisted state distinct from attention_required.
- attention_required and blocked use distinct semantics and user copy, and resume and deep links work for both states.
- A wizard leaves blocked only on one of the four clear conditions; reopening it alone neither clears blocked nor resets clarification_round_count.
- No live Plans unit routes wizard_status or the wizard blocked lifecycle to retired Plans/chain-wizard-flexibility.md.
- No WorkNodes, NodeSeeds, executable queues, implementation files, or production build tasks are created by this PlanUnit.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
risk_class: wizard_lifecycle_owner_drift
reasoning_tier: high
context_scope: closure_owner_answers_20261105
implementation_surfaces:
- Plans/Planning_Wizard.md
- Plans/Decision_Policy.md
- Plans/Contracts_V0.md
- Plans/storage-plan.md
- Plans/FinalGUISpec.md
node_compile_hint:
  mode: wizard_status_blocked_lifecycle_owner
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-330
- Plans/chain-wizard-flexibility.md#CWF-013 (retired source lineage, section 2.2 canonical wizard_status definition)
- Plans/chain-wizard-flexibility.md#CWF-014 (retired source lineage, blocked persistence aliases)
- Plans/chain-wizard-flexibility.md#CWF-103 (retired source lineage, section 15.2 wizard state transition)
- Plans/chain-wizard-flexibility.md#CWF-129 (retired source lineage, attention_required versus blocked)
- Plans/chain-wizard-flexibility.md#CWF-130 (retired source lineage, blocked controls and rewrite stop)
- Plans/chain-wizard-flexibility.md#CWF-131 (retired source lineage, attention and blocked resume packet)
- Plans/chain-wizard-flexibility.md#CWF-135 (retired source lineage, wizard status UX differentiation)
- Plans/chain-wizard-flexibility.md#CWF-136 (retired source lineage, block escalation thresholds)
- Plans/chain-wizard-flexibility.md#CWF-137 (retired source lineage, canonical wizard blocked record)
- Plans/chain-wizard-flexibility.md#CWF-138 (retired source lineage, blocked clear and counter preservation)
preserved_exact_tokens:
- wizard_status
- setup
- requirements
- interview
- validating
- attention_required
- blocked
- ready_to_execute
- complete
- cancelled
- blocked_reason_code
- clarification_round_count
- attempted_recovery_action_ids[]
- attention_required_report_path
- wizard_attention_required
- wizard_blocked
- is_blocked
- blocked_info
- blocked_state
- blocked_episode_ref
- investigation.budget_exhausted
- budget_kind
- DL-330
negative_constraints:
- Do not conflate wizard_status with Builder bundle state, agent activity run state, or executor node status.
- Do not collapse blocked into attention_required.
- Do not introduce the legacy blocked field aliases in new wizard state.
- Do not route wizard_status or the wizard blocked lifecycle back to retired Plans/chain-wizard-flexibility.md.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/Decision_Policy.md
- Plans/Contracts_V0.md
- Plans/FinalGUISpec.md
```

ContractRef: ContractName:Plans/Planning_Wizard.md#PWIZ-038, ContractName:Plans/Decision_Policy.md#DP-064, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/FinalGUISpec.md

## Command payload definitions (DL-333, 2026-11-05)

### PWIZ-109 - Planning Wizard Command Payload Definitions

```yaml
plan_unit_id: PWIZ-109
unit_type: command_contract
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Typed payload definitions for the twelve cmd.planning_wizard.* commands that UI_Command_Catalog
  UCC-098 registers and UCC-230 routes to this doc (DL-333). Each command's field list is the runtime
  contract row keyed by its catalog id in Plans/prd_planning_runtime_contracts.json
  ui_command_contracts (DL-333 coordinator resolution 1); that file's former ids are recorded
  compatibility aliases, and the catalog row's payload summary column is history. Planning Wizard
  owns wizard_status and its attention_required and blocked states (DL-330); the runtime contract's
  owner disabled states map to the overlay's closed codes through UCC-230 owner_state_code_map, and
  the owner words stay display detail. The definitions block below gives each command its args,
  owner result and narrowed error and disabled-reason codes in pm.command_payload_definitions.v1.
  The catalog keeps ids, labels, availability and aliases; the strict schema overlay keeps the
  common envelope and the closed code sets.
gui_related: true
gui_classification_reason: Defines the arguments of user-visible Planning Wizard start, topic, amendment and Approve And Build commands.
depends_on: [UCC-230, UCC-097, UCC-098, DL-333, DL-330, DL-341, CV-333, PWIZ-001, PWIZ-003, PWIZ-014]
unblocks: []
acceptance_criteria:
  - Every command that UCC-230 routes to PWIZ-109 has exactly one definition in the block below.
  - Every field has a vocabulary type, required, default and provenance; every gap field says what was missing.
  - error_codes and disabled_reason_codes stay inside the overlay's closed sets.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-command-payload-defs-check.py
  - python3 scripts/pm-plan-index.py validate
risk_class: command_payload_shape_drift
reasoning_tier: high
context_scope: ucc_049_105_typed_definitions
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/UI_Command_Catalog.md]
node_compile_hint: {mode: command_payload_definitions, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "T3 thread 1338d738-7bb4-47b2-852e-38a876cb8521, 2026-11-05T02:48:03Z: Jared's answer \"approve all\" to Q5"
  - "Plans/prd_planning_runtime_contracts.json ui_command_contracts and planning_wizard_runtime (field lists under the catalog ids; DL-333 resolution 1)"
  - "/mnt/Cursor/PuppetMaster-Evidence/closure-reaudit-20261104/owner-answers/q5/inventory.jsonl"
preserved_exact_tokens: [cmd.planning_wizard.start, cmd.planning_wizard.topic.open, cmd.planning_wizard.topic.add, cmd.planning_wizard.topic.split, cmd.planning_wizard.topic.merge, cmd.planning_wizard.topic.rename, cmd.planning_wizard.topic.reorder, cmd.planning_wizard.topic.mark_impacted, cmd.planning_wizard.topic.defer, cmd.planning_wizard.topic.reopen, cmd.planning_wizard.amendment.accept, cmd.planning_wizard.approve_and_build]
negative_constraints:
  - Do not add payload fields to UI_Command_Catalog command rows.
  - Do not define a payload for an alias, retired, non-alias or source-lineage token; the runtime contract file's former ids are compatibility aliases and never dispatch.
  - Do not change the Approve And Build CAS field set (PWIZ-014) or the three input seed families (PWIZ-001) through these definitions.
owner_hints: [Plans/UI_Command_Catalog.md, Plans/Decision_Policy.md]
```

```yaml
command_payload_definitions:
  format: pm.command_payload_definitions.v1
  owner_unit: PWIZ-109
  overlay: Plans/UI_Command_Catalog.md#UCC-230
  definitions:
    - command_id: cmd.planning_wizard.start
      ucc_units: [UCC-098, UCC-097]
      command_kind: navigation_wrapper
      response_kind: owner_operation
      args:
        approved_prd_pack_ref:
          type: ref
          required: false
          default: none
          provenance: gap
          gap_note: >-
            The runtime payload_contract lists approved_prd_pack_ref, but PWIZ-001 accepts exactly
            three input seed families (ApprovedPRDPack, normalized_requirements_pack,
            assistant_chat_handoff_seed) and the runtime field list names a field for only the first.
            JUDGMENT: optional ref for the ApprovedPRDPack seed; the other two seed identities have no
            field in the runtime list and none is invented here. The history column's "normalized
            requirements input" and "testing policy snapshot" name inputs the runtime list does not
            carry and stay open.
        project_context_snapshot_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.start; guard project_context_current with owner state missing_project_context (owner_state_code_map -> not_configured); planning_wizard_runtime input_seed_contracts: project_context_snapshot_ref is a required field of each of the three seed contracts (ApprovedPRDPack, normalized_requirements_pack, assistant_chat_handoff_seed)"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:PlanningWizardStartResultV1
      error_codes: [invalid_route, invalid_args, permission_denied, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [stale_projection, not_configured]
      owner_state_codes:
        - {owner_state: stale_pack, code: stale_projection}
        - {owner_state: missing_project_context, code: not_configured}
      judgments:
        - key: response_kind
          choice: owner_operation
          gap_note: >-
            The runtime row makes start a navigation_wrapper, and CV-333 gives no response_kind for it. It is
            owner_operation because the row's result_contract is a PlanningRun and its receipt effect is
            planning_run_created (Plans/prd_planning_runtime_contracts.json ui_command_contracts): the owner creates
            or opens a durable run, which a local projection cannot carry.
      aliases:
        - {command_id: cmd.planning_wizard.start_from_prd, kind: compatibility_alias,
           source: "Plans/prd_planning_runtime_contracts.json ui_command_contracts alias_command_ids; UCC-230 non_definition_tokens (DL-333 resolution 1)"}
    - command_id: cmd.planning_wizard.topic.open
      ucc_units: [UCC-098, UCC-097]
      command_kind: navigation_wrapper
      response_kind: owner_operation
      args:
        planning_run_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "catalog row cmd.planning_wizard.topic.open (Concrete PRD Builder, Planning Wizard, and Plan Compile command rows); runtime contract payload_contract; topic_map required field planning_run_id (planning_wizard_runtime.records)"
        topic_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "catalog row cmd.planning_wizard.topic.open; runtime contract payload_contract; guard topic_exists"
        expected_topic_map_version:
          type: integer
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The catalog row and runtime contract name expected_topic_map_version; the topic_map record
            carries version (planning_wizard_runtime.records) but no type is stated. JUDGMENT: typed
            integer as a monotonic map version; a string form is not ruled out.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:PlanningWizardTopicOpenResultV1
      error_codes: [invalid_route, invalid_args, permission_denied, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [stale_projection]
      owner_state_codes:
        - {owner_state: stale_topic_map_version, code: stale_projection}
      judgments:
        - key: response_kind
          choice: owner_operation
          gap_note: >-
            The runtime row makes topic.open a navigation_wrapper, and CV-333 gives no response_kind for it. It is
            owner_operation because the row returns selected_topic_projection_ref with the receipt effect
            topic_projection_selected (Plans/prd_planning_runtime_contracts.json ui_command_contracts), an owner
            result.
      aliases: []
    - command_id: cmd.planning_wizard.topic.add
      ucc_units: [UCC-098, UCC-097]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        planning_run_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.topic.add; topic_map required field planning_run_id (planning_wizard_runtime.records)"
        topic_seed:
          type: string
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The runtime contract names topic_seed and PWIZ-003 derives topics from the input pack,
            context, work intent, risk and known defaults, but no field shape is stated and the
            vocabulary's object type needs named fields canon does not give. JUDGMENT: typed as an
            opaque seed string pending a typed seed contract; a structured object stays open.
        source_refs:
          type: list
          required: true
          default: none
          item: {type: ref}
          constraints: {min_items: 1}
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.topic.add; list of refs per the UCC-230 *_ref typing; min_items 1 from the topic_operation_event invariant 'operation source_refs are non-empty' (Plans/prd_planning_runtime_contracts.json planning_wizard_runtime.records); PWIZ-003 records source refs with every topic operation"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:PlanningWizardTopicOperationResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, handler_unavailable, internal_error]
      disabled_reason_codes: [degraded]
      owner_state_codes:
        - {owner_state: ledger_sync_blocked, code: degraded}
      aliases:
        - {command_id: cmd.planning_wizard.add_topic, kind: compatibility_alias,
           source: "Plans/prd_planning_runtime_contracts.json ui_command_contracts alias_command_ids; UCC-230 non_definition_tokens (DL-333 resolution 1)"}
    - command_id: cmd.planning_wizard.topic.split
      ucc_units: [UCC-098, UCC-097]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        topic_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.topic.split; guard topic_ready_for_operation"
        split_plan:
          type: string
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The runtime contract names split_plan and the history column says "split descriptors", but
            no field shape is stated and the vocabulary's object type needs named fields canon does
            not give. JUDGMENT: typed as an opaque plan string pending a typed split contract; a
            structured object stays open.
        source_refs:
          type: list
          required: true
          default: none
          item: {type: ref}
          constraints: {min_items: 1}
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.topic.split; list of refs per the UCC-230 *_ref typing; min_items 1 from the topic_operation_event invariant 'operation source_refs are non-empty' (Plans/prd_planning_runtime_contracts.json planning_wizard_runtime.records); PWIZ-003 records source refs with every topic operation"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:PlanningWizardTopicOperationResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      owner_state_codes:
        - {owner_state: topic_busy, code: blocked_state_required}
      aliases:
        - {command_id: cmd.planning_wizard.split_topic, kind: compatibility_alias,
           source: "Plans/prd_planning_runtime_contracts.json ui_command_contracts alias_command_ids; UCC-230 non_definition_tokens (DL-333 resolution 1)"}
    - command_id: cmd.planning_wizard.topic.merge
      ucc_units: [UCC-098, UCC-097]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        topic_ids:
          type: list
          required: true
          default: none
          item: {type: id}
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.topic.merge; list of ids per the UCC-230 *_id typing; guard topics_compatible; PWIZ-003 lists merge among the topic operations and states no item bound, so none is written"
        merge_reason:
          type: string
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The runtime contract names merge_reason with no type or bounds; the history column's
            "target label" input has no field in the runtime list. JUDGMENT: typed string with no
            bounds; bounds stay open.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:PlanningWizardTopicOperationResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      owner_state_codes:
        - {owner_state: dependency_conflict, code: blocked_state_required}
      judgments:
        - key: omitted:source_refs
          choice: omitted
          gap_note: >-
            Canon conflict inside the runtime file: topic_operation_event requires source_refs for every topic
            operation and its invariant says "operation source_refs are non-empty"
            (planning_wizard_runtime.records), and PWIZ-003 records source refs with every operation, but the merge
            row's payload_contract (topic_ids, merge_reason) has no source_refs. DL-333 resolution 1 makes the row's
            field list canonical, so the field is not added; the runtime file needs the fix.
      aliases:
        - {command_id: cmd.planning_wizard.merge_topic, kind: compatibility_alias,
           source: "Plans/prd_planning_runtime_contracts.json ui_command_contracts alias_command_ids; UCC-230 non_definition_tokens (DL-333 resolution 1)"}
    - command_id: cmd.planning_wizard.topic.rename
      ucc_units: [UCC-098, UCC-097]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        topic_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.topic.rename; guard topic_exists"
        new_title:
          type: string
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The runtime contract names new_title (the history column says "new label") with no type or
            bounds. JUDGMENT: typed string with no bounds; bounds stay open.
        reason:
          type: string
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The runtime contract names reason with no type or bounds; JUDGMENT: typed string with no
            bounds.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:PlanningWizardTopicOperationResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      owner_state_codes:
        - {owner_state: duplicate_title, code: blocked_state_required}
      judgments:
        - key: omitted:source_refs
          choice: omitted
          gap_note: >-
            Canon conflict inside the runtime file: topic_operation_event requires non-empty source_refs and names
            rename as an explicit operation (planning_wizard_runtime.records), and PWIZ-003 records source refs with
            every operation, but the rename row's payload_contract (topic_id, new_title, reason) has none. DL-333
            resolution 1 makes the row's field list canonical, so the field is not added; the runtime file needs
            the fix.
      aliases:
        - {command_id: cmd.planning_wizard.rename_topic, kind: compatibility_alias,
           source: "Plans/prd_planning_runtime_contracts.json ui_command_contracts alias_command_ids; UCC-230 non_definition_tokens (DL-333 resolution 1)"}
    - command_id: cmd.planning_wizard.topic.reorder
      ucc_units: [UCC-098, UCC-097]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        topic_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.topic.reorder; the history column's before/after target names the neighbours, not separate fields"
        target_order:
          type: integer
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The runtime contract names target_order with no type; JUDGMENT: typed integer as a
            position in the topic order; whether it is an absolute index or relative to the
            before/after target is not stated and stays open.
        reason:
          type: string
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The runtime contract names reason with no type or bounds; JUDGMENT: typed string with no
            bounds.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:PlanningWizardTopicOperationResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      owner_state_codes:
        - {owner_state: dependency_order_conflict, code: blocked_state_required}
      judgments:
        - key: omitted:source_refs
          choice: omitted
          gap_note: >-
            Canon conflict inside the runtime file: topic_operation_event requires non-empty source_refs and names
            reorder as an explicit operation (planning_wizard_runtime.records), and PWIZ-003 records source refs
            with every operation, but the reorder row's payload_contract (topic_id, target_order, reason) has none.
            DL-333 resolution 1 makes the row's field list canonical, so the field is not added; the runtime file
            needs the fix.
      aliases:
        - {command_id: cmd.planning_wizard.reorder_topic, kind: compatibility_alias,
           source: "Plans/prd_planning_runtime_contracts.json ui_command_contracts alias_command_ids; UCC-230 non_definition_tokens (DL-333 resolution 1)"}
    - command_id: cmd.planning_wizard.topic.mark_impacted
      ucc_units: [UCC-098, UCC-097]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        topic_ids:
          type: list
          required: true
          default: none
          item: {type: id}
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.topic.mark_impacted; PWIZ-005 propagates impact through typed topic dependencies"
        impact_reason:
          type: string
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The runtime contract names impact_reason with no type or bounds; the history column's
            "dependency refs" input has no field in the runtime list. JUDGMENT: typed string with no
            bounds.
        source_refs:
          type: list
          required: true
          default: none
          item: {type: ref}
          constraints: {min_items: 1}
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.topic.mark_impacted; list of refs per the UCC-230 *_ref typing; min_items 1 from the topic_operation_event invariant 'operation source_refs are non-empty' (Plans/prd_planning_runtime_contracts.json planning_wizard_runtime.records); PWIZ-003 records source refs with every topic operation"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:PlanningWizardMarkImpactedResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      owner_state_codes:
        - {owner_state: missing_impact_evidence, code: blocked_state_required}
      aliases:
        - {command_id: cmd.planning_wizard.mark_impacted, kind: compatibility_alias,
           source: "Plans/prd_planning_runtime_contracts.json ui_command_contracts alias_command_ids; UCC-230 non_definition_tokens (DL-333 resolution 1)"}
    - command_id: cmd.planning_wizard.topic.defer
      ucc_units: [UCC-098, UCC-097]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        topic_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.topic.defer; guard defer_allowed"
        defer_reason:
          type: string
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The runtime contract names defer_reason with no type or bounds; the history column's
            "dependency/currentness refs" input has no field in the runtime list. JUDGMENT: typed
            string with no bounds.
        reopen_condition:
          type: string
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The runtime contract names reopen_condition with no type or shape; JUDGMENT: typed string
            with no bounds; whether it is a free-form condition or a typed predicate stays open.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:PlanningWizardTopicOperationResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      owner_state_codes:
        - {owner_state: required_topic, code: blocked_state_required}
      judgments:
        - key: omitted:source_refs
          choice: omitted
          gap_note: >-
            Canon conflict inside the runtime file: topic_operation_event requires non-empty source_refs for every
            topic operation (planning_wizard_runtime.records), and PWIZ-003 records source refs with every
            operation, but the defer row's payload_contract (topic_id, defer_reason, reopen_condition) has none.
            DL-333 resolution 1 makes the row's field list canonical, so the field is not added; the runtime file
            needs the fix.
      aliases:
        - {command_id: cmd.planning_wizard.defer_topic, kind: compatibility_alias,
           source: "Plans/prd_planning_runtime_contracts.json ui_command_contracts alias_command_ids; UCC-230 non_definition_tokens (DL-333 resolution 1)"}
    - command_id: cmd.planning_wizard.topic.reopen
      ucc_units: [UCC-098, UCC-097]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        topic_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.topic.reopen; guard topic_reopenable"
        reason:
          type: string
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The runtime contract names reason with no type or bounds; the history column's
            "currentness refs" input has no field in the runtime list. JUDGMENT: typed string with no
            bounds.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:PlanningWizardTopicOperationResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      owner_state_codes:
        - {owner_state: topic_not_deferred_or_ready, code: blocked_state_required}
      judgments:
        - key: omitted:source_refs
          choice: omitted
          gap_note: >-
            Canon conflict inside the runtime file: topic_operation_event requires non-empty source_refs for every
            topic operation (planning_wizard_runtime.records), and PWIZ-003 records source refs with every
            operation, but the reopen row's payload_contract (topic_id, reason) has none. DL-333 resolution 1 makes
            the row's field list canonical, so the field is not added; the runtime file needs the fix.
      aliases:
        - {command_id: cmd.planning_wizard.reopen_topic, kind: compatibility_alias,
           source: "Plans/prd_planning_runtime_contracts.json ui_command_contracts alias_command_ids; UCC-230 non_definition_tokens (DL-333 resolution 1)"}
    - command_id: cmd.planning_wizard.amendment.accept
      ucc_units: [UCC-098, UCC-097]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        amendment_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.amendment.accept; planning_amendment required field amendment_id"
        source_refs:
          type: list
          required: true
          default: none
          item: {type: ref}
          constraints: {min_items: 1}
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.amendment.accept; planning_amendment required field source_refs; list of refs per the UCC-230 *_ref typing; min_items 1 from the guard source_refs_present, its owner state missing_source_lineage and the planning_amendment invariant 'accepted amendments require source evidence and approver' (planning_wizard_runtime.records)"
        approver_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.amendment.accept; planning_amendment required field approver_ref; guard approver_present with owner state missing_approver (owner_state_code_map -> permission_required)"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:PlanningWizardAmendmentAcceptResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required, permission_required]
      owner_state_codes:
        - {owner_state: missing_source_lineage, code: blocked_state_required}
        - {owner_state: missing_approver, code: permission_required}
      aliases:
        - {command_id: cmd.planning_wizard.accept_amendment, kind: compatibility_alias,
           source: "Plans/prd_planning_runtime_contracts.json ui_command_contracts alias_command_ids; UCC-230 non_definition_tokens (DL-333 resolution 1)"}
    - command_id: cmd.planning_wizard.approve_and_build
      ucc_units: [UCC-098, UCC-097]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        project_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "UCC-230 envelope common optional project_id restated required; the approval payload carries project_id (Planning_Wizard.md:103; catalog row UI_Command_Catalog.md:8585), and it is the first of the runtime row's idempotency_key_fields (Plans/prd_planning_runtime_contracts.json ui_command_contracts)"
        idempotency_key:
          type: string
          required: true
          default: none
          constraints: {max_length: 256}
          provenance: canon
          source: "UCC-230 envelope common optional idempotency_key (string, max_length 256) restated required; the approval payload carries the deterministic idempotency key (Planning_Wizard.md:103; UI_Command_Catalog.md:8585), derived from the runtime row's idempotency_key_fields; PWIZ-014 duplicate-delivery rule (Planning_Wizard.md:819, :830)"
        planning_run_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.approve_and_build; approve_and_build_cas_fields (planning_wizard_runtime)"
        planning_run_revision:
          type: integer
          required: true
          default: none
          provenance: gap
          gap_note: >-
            approve_and_build_cas_fields names planning_run_revision (PWIZ-014 "exact PlanningRun
            revision") with no type; JUDGMENT: typed integer as a monotonic revision counter; a string
            form is not ruled out.
        named_plan_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.approve_and_build; approve_and_build_cas_fields; the NamedPlan owner-join contract (PWIZ-001)"
        topic_map_version:
          type: integer
          required: true
          default: none
          provenance: gap
          gap_note: >-
            approve_and_build_cas_fields names topic_map_version with no type; JUDGMENT: typed integer
            as a monotonic map version, as in cmd.planning_wizard.topic.open.
        approved_plan_pack_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.approve_and_build; approve_and_build_cas_fields; the ApprovedPlanPack identity (PWIZ-010, Planning_Wizard.md:718; PWIZ-014, :819)"
        pack_version:
          type: integer
          required: true
          default: none
          provenance: gap
          gap_note: >-
            approve_and_build_cas_fields names pack_version with no type; JUDGMENT: typed integer as a
            monotonic pack version.
        pack_hash:
          type: sha256
          required: true
          default: none
          provenance: gap
          gap_note: >-
            PWIZ-014 requires the pack hash without naming the algorithm. JUDGMENT: typed sha256 to
            match the vocabulary's hash type and the repository's SHA-256 convention; the algorithm
            choice stays open.
        project_context_snapshot_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.planning_wizard.approve_and_build; planning_wizard_runtime input_seed_contracts: project_context_snapshot_ref is a required field of each of the three seed contracts (ApprovedPRDPack, normalized_requirements_pack, assistant_chat_handoff_seed)"
        project_context_snapshot_hash:
          type: sha256
          required: true
          default: none
          provenance: gap
          gap_note: >-
            approve_and_build_cas_fields names the project-context snapshot hash without an algorithm;
            JUDGMENT: typed sha256 as with pack_hash.
        planunit_index_hash:
          type: sha256
          required: true
          default: none
          provenance: gap
          gap_note: >-
            approve_and_build_cas_fields names the PlanUnit index hash without an algorithm; JUDGMENT:
            typed sha256 as with pack_hash.
        acceptance_unit_index_hash:
          type: sha256
          required: true
          default: none
          provenance: gap
          gap_note: >-
            approve_and_build_cas_fields names the acceptance-unit index hash without an algorithm;
            JUDGMENT: typed sha256 as with pack_hash.
        testing_policy_hash:
          type: sha256
          required: true
          default: none
          provenance: gap
          gap_note: >-
            approve_and_build_cas_fields names the testing policy hash without an algorithm; JUDGMENT:
            typed sha256 as with pack_hash.
        final_audit_closure_hash:
          type: sha256
          required: true
          default: none
          provenance: gap
          gap_note: >-
            approve_and_build_cas_fields names the final audit/closure hash without an algorithm;
            JUDGMENT: typed sha256 as with pack_hash.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:PlanningWizardApproveAndBuildResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required, stale_projection]
      owner_state_codes:
        - {owner_state: topics_not_ready, code: blocked_state_required}
        - {owner_state: zero_incomplete_failed, code: blocked_state_required}
        - {owner_state: stale_project_context, code: stale_projection}
        - {owner_state: stale_planning_run_revision, code: stale_projection}
        - {owner_state: stale_named_plan, code: stale_projection}
        - {owner_state: stale_topic_map_version, code: stale_projection}
        - {owner_state: stale_approved_plan_pack, code: stale_projection}
        - {owner_state: stale_planunit_index, code: stale_projection}
        - {owner_state: stale_acceptance_index, code: stale_projection}
        - {owner_state: stale_testing_policy, code: stale_projection}
        - {owner_state: stale_final_audit_closure, code: stale_projection}
      judgments:
        - key: field:project_id
          choice: restated required from the envelope's common optional project_id
          gap_note: >-
            Canon conflict. The owner prose (Planning_Wizard.md:103) and the catalog row (UI_Command_Catalog.md:8585)
            put project_id in the approval payload, and the runtime row's idempotency_key_fields start with it, but
            the runtime payload_contract leaves it out (Plans/prd_planning_runtime_contracts.json
            ui_command_contracts). The definition keeps the runtime field list as DL-333 resolution 1 requires and
            makes the envelope's project_id required, which the narrowing rule allows, so the deterministic key PWIZ-014
            relies on can be derived from the payload.
        - key: field:idempotency_key
          choice: restated required from the envelope's common optional idempotency_key
          gap_note: >-
            The runtime payload_contract does not list it, but Planning_Wizard.md:103 and the catalog row
            (UI_Command_Catalog.md:8585) put the "deterministic idempotency key" in the payload, and PWIZ-014 says
            duplicate delivery with the same CAS inputs and idempotency key returns the same PlanCompileRun
            (Planning_Wizard.md:819, :830). A dispatch without it could not meet that rule, so the envelope field is
            made required (narrowing only; its type stays the envelope's).
      aliases: []
  results:
    PlanningWizardStartResultV1:
      fields:
        PlanningRun: {type: ref, required: true, default: none, provenance: gap, gap_note: "result_contract token of the runtime row; the created or opened PlanningRun record (Planning_Wizard.md:1649 fields); no typed result contract"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "planning_run_created effect of the runtime row; no typed result contract"}
    PlanningWizardTopicOpenResultV1:
      fields:
        selected_topic_projection_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "result_contract token of the runtime row; topic_projection_selected effect; no typed result contract"}
    PlanningWizardTopicOperationResultV1:
      fields:
        topic_operation_receipt: {type: ref, required: true, default: none, provenance: gap, gap_note: "result_contract token shared by the add/split/merge/rename/reorder/defer/reopen rows; topic_operation_event record exists but no typed result contract does"}
    PlanningWizardMarkImpactedResultV1:
      fields:
        invalidation_receipt: {type: ref, required: true, default: none, provenance: gap, gap_note: "result_contract token of the runtime row; topics_invalidated effect; no typed result contract"}
    PlanningWizardAmendmentAcceptResultV1:
      fields:
        amendment_receipt: {type: ref, required: true, default: none, provenance: gap, gap_note: "result_contract token of the runtime row; amendment_accepted effect; no typed result contract"}
    PlanningWizardApproveAndBuildResultV1:
      fields:
        plan_compile_run_id: {type: id, required: true, default: none, provenance: gap, gap_note: "result_contract token of the runtime row; PWIZ-014 returns the PlanCompileRun identity synchronously; no typed result contract"}
        launch_state: {type: string, required: true, default: none, provenance: gap, gap_note: "result_contract token of the runtime row; no value set stated, typed string pending that enum"}
        approval_receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "result_contract token of the runtime row; approval receipt effect; no typed result contract"}
        approval_cas_receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "result_contract token of the runtime row; approval_cas_receipt effect (PWIZ-014 atomic write); no typed result contract"}
```

### PWIZ-097 - Deferred Intake wizard.opened Observation

```yaml
plan_unit_id: PWIZ-097
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: |-
  wizard.opened is a newly authored technical event binding under DL-045 for the already specified UCC-032 deferred Planning Wizard intake; it does not revive Chain Wizard or alias another event name. UCC-002/current section 2.1A normalizes cmd.project.chain_wizard_open_deferred as a compatibility command spelling before admission, and PWIZ-001 admits exactly ApprovedPRDPack, normalized_requirements_pack and assistant_chat_handoff_seed. PWIZ-002/SP-216 own the real PlanningRun, Named Plan, thread_group_id and actual planning_wizard/intake child identity. Observe the existing successful open result for the real Project and actual current PlanningRun intake child, after owner route/currentness and permission validation. Opening is not proof of seed acceptance; a route click, attempt or failed open emits nothing. predecessor_event_id is null. This event never creates or selects a child on replay. The exact producer is emitter.wizard_opened@1.0.0, the current Planning Wizard deferred-intake owner continuation, never a GUI callback or generic projector. An admitted current command result supplies actual immutable request_id, child, source seed version/hash, parent joins and project-context refs; focus, fabricated Project, raw transcript and old Chain Wizard lifecycle are refused. Source refs preserve warnings, amendments/lineage and all compatible work-intent axes from the current seed; neither this fact nor its reader edits those owners. CV-594 owns the independent closed payload and identity recipe; Plans/storage-plan.md#wizard-opened-original-custody owns its independent original source, SP-286 receipt, SP-278 history and withdrawal contract. Current writes remain disabled pending this exact family's later admission and retention disposition. This observation changes no existing product action or user-visible result boundary. Original custody and restore remain independently required; a successful static fixture never supplies native source authority.

  PNC-019 s4r retention binding for `wizard.opened` (2026-11-14).

  Event history `retention_policy_ref = RP-AUTHORITY-INDEFINITE@1.0.0`, under DL-401.

  Use the existing policy object unchanged: {"anchor_kind": "creation", "cardinality_scope": null, "expiry_action": "none", "max_cardinality": null, "overflow_action": "fail_closed", "ttl_seconds": null}.

  This paragraph supersedes earlier pending statements only for the exact assigned facets above. All independent source, receipt, referenced-body and backup lifetimes remain with their own owners. Legal/investigation holds, required references, recovery, rollback, maintenance, protected backups and latest-25-run protection override cleanup without granting access. No unexpired/protected eviction for space, no retry anchor renewal, no hold release, admission, native proof or governance clearance is granted.

  DL-508 assigns exact original `wizard_open_evidence` to `RP-CHAT-THREAD-LIFETIME@1.0.0`, preserving its original owning chat and deletion/hold rules. The separate wizard event remains indefinite under DL-401 G17; a source reference cannot prolong the chat record.


  Current selected assignment (2026-11-19): wizard.opened@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2431. Its event history selects RP-AUTHORITY-INDEFINITE@1.0.0; Plans/Planning_Wizard.md#PWIZ-097 owns the event policy's existing anchors, counts, holds and deletion rules. Separate stored-value assignment: wizard_open_evidence uses RP-CHAT-THREAD-LIFETIME@1.0.0 under Plans/Decision_Log.md#DL-508; this assigns that stored value, not event history. Original sources and coherent backups retain their independent owner policies; the event lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope, original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance seal follows.
gui_related: false
gui_classification_reason: Defines original event/source custody and read contracts, without a presentation change.
depends_on:
- PWIZ-001
- PWIZ-002
- UCC-032
- SP-216
unblocks: []
acceptance_criteria:
  - "Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «Prepared without family admission; retention remains PENDING_RETENTION_DECISION.»"
  - "The complete positive and negative static oracles pass; native execution is NOT_RUN."
validation_surfaces:
- python3 scripts/pm_bundle_revision_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_identity_custody
reasoning_tier: high
context_scope: event_authority_wave2_dcw_fix1
implementation_surfaces:
- Plans/Planning_Wizard.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
preserved_exact_tokens:
- wizard.opened
negative_constraints:
- No event admission, retention choice, new UI behavior, native execution claim or governance seal.
```


### PWIZ-098 - Deferred Intake wizard.deferred_payload.loaded Observation

```yaml
plan_unit_id: PWIZ-098
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: |-
  wizard.deferred_payload.loaded is a newly authored technical event binding under DL-045 for the already specified UCC-032 deferred Planning Wizard intake; it does not revive Chain Wizard or alias another event name. UCC-002/current section 2.1A normalizes cmd.project.chain_wizard_open_deferred as a compatibility command spelling before admission, and PWIZ-001 admits exactly ApprovedPRDPack, normalized_requirements_pack and assistant_chat_handoff_seed. PWIZ-002/SP-216 own the real PlanningRun, Named Plan, thread_group_id and actual planning_wizard/intake child identity. Observe the existing successful acceptance/loading result of one PWIZ-001 canonical seed into the actual current PlanningRun intake child. The original successful open event and its exact first receipt must already resolve; predecessor_event_id is that wizard.opened event for the same original request, child, Project, Named Plan, seed and context. Loading is distinct from opening; route-open, a stale seed, unsupported raw legacy payload or failed load emits nothing. Receipt-backed acceptance is not a compile/approval/execution grant. The exact producer is emitter.wizard_deferred_payload_loaded@1.0.0, the current Planning Wizard deferred-intake owner continuation, never a GUI callback or generic projector. An admitted current command result supplies actual immutable request_id, child, source seed version/hash, parent joins and project-context refs; focus, fabricated Project, raw transcript and old Chain Wizard lifecycle are refused. Source refs preserve warnings, amendments/lineage and all compatible work-intent axes from the current seed; neither this fact nor its reader edits those owners. CV-595 owns the independent closed payload and identity recipe; Plans/storage-plan.md#wizard-deferred-payload-loaded-original-custody owns its independent original source, SP-286 receipt, SP-278 history and withdrawal contract. Current writes remain disabled pending this exact family's later admission and retention disposition. This observation changes no existing product action or user-visible result boundary. Original custody and restore remain independently required; a successful static fixture never supplies native source authority.

  PNC-019 s4r retention binding for `wizard.deferred_payload.loaded` (2026-11-14).

  Event history `retention_policy_ref = RP-AUTHORITY-INDEFINITE@1.0.0`, under DL-401.

  Use the existing policy object unchanged: {"anchor_kind": "creation", "cardinality_scope": null, "expiry_action": "none", "max_cardinality": null, "overflow_action": "fail_closed", "ttl_seconds": null}.

  This paragraph supersedes earlier pending statements only for the exact assigned facets above. All independent source, receipt, referenced-body and backup lifetimes remain with their own owners. Legal/investigation holds, required references, recovery, rollback, maintenance, protected backups and latest-25-run protection override cleanup without granting access. No unexpired/protected eviction for space, no retry anchor renewal, no hold release, admission, native proof or governance clearance is granted.

  DL-508 assigns exact original `wizard_seed_load_evidence` to `RP-CHAT-THREAD-LIFETIME@1.0.0`, preserving its original owning chat and deletion/hold rules. The separate wizard event remains indefinite under DL-401 G17; a source reference cannot prolong the chat record.


  Current selected assignment (2026-11-19): wizard.deferred_payload.loaded@1.0.0 is registered for project_only in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2430. Its event history selects RP-AUTHORITY-INDEFINITE@1.0.0; Plans/Planning_Wizard.md#PWIZ-098 owns the event policy's existing anchors, counts, holds and deletion rules. Separate stored-value assignment: wizard_seed_load_evidence uses RP-CHAT-THREAD-LIFETIME@1.0.0 under Plans/Decision_Log.md#DL-508; this assigns that stored value, not event history. Original sources and coherent backups retain their independent owner policies; the event lifetime is not transferred to them. Current append/publication still requires the exact selected schema/scope, original custody, current permission, receipt and required producer adoption. Actual missing registration or unresolved required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice or governance seal follows.
gui_related: false
gui_classification_reason: Defines original event/source custody and read contracts, without a presentation change.
depends_on:
- PWIZ-001
- PWIZ-002
- UCC-032
- SP-216
unblocks: []
acceptance_criteria:
  - "Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «Prepared without family admission; retention remains PENDING_RETENTION_DECISION.»"
  - "The complete positive and negative static oracles pass; native execution is NOT_RUN."
validation_surfaces:
- python3 scripts/pm_bundle_revision_events.py
- python3 scripts/pm-plan-index.py validate
risk_class: event_identity_custody
reasoning_tier: high
context_scope: event_authority_wave2_dcw_fix1
implementation_surfaces:
- Plans/Planning_Wizard.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
preserved_exact_tokens:
- wizard.deferred_payload.loaded
negative_constraints:
- No event admission, retention choice, new UI behavior, native execution claim or governance seal.
```

## Spec completeness and referee checks addendum (DL-512, 2026-11-25)

Jared chose on 2026-11-24 that spec checks run while planning and when WorkNodes are made (DL-512). Build tests check
code against the plan; they cannot find a plan's own gaps or design bugs, so the Planning Wizard checks the plan
itself before Approve And Build.

### PWIZ-110 - Spec Completeness Check While Planning

```yaml
plan_unit_id: PWIZ-110
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Before a topic becomes Ready, as part of the PWIZ-006 audit, a completeness check runs over the topic's contracts;
  at final integration (PWIZ-007) it runs over every contract in the plan as part of PWIZ-011's Final Plan Pack audit. Contracts are the data shapes, events,
  commands, operations, stateful entities and requirements the plan defines. The check looks for seven kinds of
  finding: a named field without a type; an operation or command without its failure results, each with a declared
  failure code, or a declared failure of an operation, command or event for which, on any of its callable surfaces the
  contract does not declare refusal-only, the approved contract establishes none of the cases Plans/Plan_To_Node_Compilation.md#PNC-038 defines for its passing
  neighbour (an accepted call on the failure's route, an accepted alternate with the route's evidenced limit, or the surface's evidenced limit), which PNC-038 carries as a recorded gap in place of the missing passing
  neighbour; an entity whose state changes without a state machine that names its states, transitions, triggers
  and terminal states, or whose state machine leaves the outcome of a named state and operation pair unstated; a requirement without acceptance criteria or a validation surface; a pointer to a section, unit
  or artifact that does not resolve, including an operation or event without an interface binding (the callable
  surface it maps to: a route, command, function or storage port, and the observation surfaces through which its
  state and effects are read, written by the planning agent), or without an observation surface for a state or
  effect assertion its owner text states; an edge the plan leaves open, which is an input whose empty, missing or
  repeated value has no stated meaning at one of its ways in, or a point that Plans/PRD_Builder.md#PRDB-003 asks by
  name and that is neither answered nor written down as an assumption; and the same identifier
  declared with incompatible types or enumeration members for overlapping cases, or
  two statements that contradict each other. A declared failure on a surface the contract declares refusal-only, or whose surface's
  evidenced limit is established, is therefore not that finding: PNC-038 binds its refusal with its stated effect
  assertions or with that limit and records no gap. A missing meaning of an input is settled as
  safe_default_with_assumption, and one still open after the audit reaches Plans/Plan_To_Node_Compilation.md#PNC-042
  as a hole. An open point of PRDB-003 is settled as PRDB-003 says, and what has to be asked there reaches the user as
  a plain decision. Code finds a missing meaning wherever a contract lists its inputs; the Auditor looks for an open
  point of PRDB-003. Code finds, without a model
  call, what structured declarations show:
  fields without types in tables and schemas, unresolved pointers, and one identifier declared with incompatible types
  or enumeration members for overlapping cases, where one identifier is one named contract, type, enumeration, event, command or state, or one
  field path of one contract, including a field the plan declares to be the same as another by reference or explicit
  pointer; same-named fields of distinct contracts are not a code-found finding, and the Auditor judges them as possible
  drift. Declared unions, mutually exclusive routes or conditional branches, and versioned definitions are judged within
  their own scope, a selector predicate is read as a selector, and where code cannot establish that two declarations
  apply to overlapping cases, or that they are incompatible, the pair goes to the Auditor instead of failing the check. These code-found findings are part of PWIZ-028's deterministic checks and must pass; a code-found finding passes as deferred only when its declaration carries an explicit gap marker (provenance gap with a
  gap_note), and it then reaches PNC-038 as a recorded gap. A gap marker documents the deferral for the completeness
  check only and carries no approval authority: PWIZ-012's zero-incomplete gate still governs approval of any required
  detail left unresolved. A requirement without acceptance criteria whose criteria the user deferred to WorkNode
  creation keeps that finding, carried by its PWIZ-112 user_approved_incomplete_item, and a WorkNodeRequest drafted
  from it stays blocked under Plans/Plan_To_Node_Compilation.md#PNC-039 until the item closes (PWIZ-112), after its
  criteria are written, pass this check and have their tests bound. The
  PWIZ-006 Auditor agent, which may run on the same model as the topic, checks the rest, including names that drift
  and prose that contradicts itself. Its findings carry finding_level and repair_required like any review finding and
  go through PWIZ-028's one bounded repair round and affected-rows re-review. A non-blocking finding that remains
  afterwards is recorded as a PWIZ-028 open question on the plan with its PWIZ-012 gap class; it does not hold the
  topic out of Ready, and it reaches Plans/Plan_To_Node_Compilation.md#PNC-038 as a recorded gap on the affected
  contract. A blocking finding the re-review still finds is a typed blocker under PWIZ-006. A
  completeness finding takes one of the PWIZ-012 classes auto_resolvable, safe_default_with_assumption,
  defer_to_plan_compile or defer_to_worknode_system. It becomes requires_user_policy_decision only when the missing
  detail is a product-policy choice with no safe inference, and it then reaches the user as a plain decision; a
  technical detail never becomes a question for the user. A pointer is an unresolved-pointer finding only when its
  target is confirmed absent: a lookup stopped at an existing access or authority gate (such as a changed SSH host key
  awaiting the approval its own contract requires) keeps the PWIZ-012 class or typed blocker that gate defines
  (requires_external_credential, requires_user_risk_acceptance or an infrastructure blocker), goes through that gate's
  existing owner, and is retried once access returns.
gui_related: false
gui_classification_reason: Backend planning check; its findings reach the user only through existing plain decision cards.
depends_on: [DL-512, PWIZ-006, PWIZ-007, PWIZ-011, PWIZ-012, PWIZ-028]
unblocks: [PWIZ-111, PWIZ-112, PNC-038, PNC-039]
acceptance_criteria:
  - "The check runs over the topic's contracts before the topic becomes Ready and over every contract at final integration, and records each finding with its contract, kind, PWIZ-012 gap class, finding_level and outcome."
  - "Fields without types in structured declarations, unresolved pointers, and one identifier (one named contract, type, enumeration, event, command or state, or one field path of one contract, including a field declared the same as another by reference or pointer) declared with incompatible types or enumeration members for overlapping cases are found by code without a model call, and must pass as PWIZ-028 deterministic checks; same-named fields of distinct contracts are left to the Auditor as possible drift; a lawful conditional pair, such as a terminal route's null target beside a continuing route's stage name, passes, a genuine same-scope conflict fails, and uncertain overlap, or established overlap with unresolved type or enumeration-member compatibility, goes to the Auditor."
  - "A plan with a search field and no word on an empty search gives one finding, and so does a plan with bookings and no word on how many fit or what a full one says. The first is settled without the user, the second reaches the user as a plain decision."
  - "A plan that comes from a chat has bookings and no word on who sees the names: the user is asked. The chat said that twelve people fit: that is not asked again. Wrong: the names stand on the public page and nobody was asked, because this plan never had a PRD."
  - "Auditor-found findings go through PWIZ-028's bounded round; non-blocking ones left are recorded as open questions and as recorded gaps for PNC-038 and do not hold the topic out of Ready, and a blocking one left is a PWIZ-006 typed blocker."
  - "Every operation or event has an interface binding that resolves, including an observation surface for every owner-stated state or effect assertion, or a completeness finding of the pointer kind when the binding or surface is confirmed missing; a lookup blocked at an existing access or authority gate keeps that gate's class or blocker and is retried once access returns."
  - "No completeness finding becomes a technical question to the user; only a product-policy gap reaches the user, as a plain decision; a lookup stopped at an access or authority gate keeps that gate's PWIZ-012 class or typed blocker and is retried once access returns, never recorded as an unresolved pointer."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: spec_gap_escape
reasoning_tier: high
context_scope: planning_spec_checks
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Plan_To_Node_Compilation.md, Plans/Automated_Testing_System.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-512
  - "/mnt/Cursor/share/puppet-master/2026-11-04-program/streams/C-REPORT.md, section 'Open findings left for the canon owners' (thin specs: fields without types, missing failure results, retry rules, state machines and acceptance criteria; contradictions and drift)"
preserved_exact_tokens:
  - "completeness check"
  - "finding_level"
  - "repair_required"
  - "auto_resolvable"
  - "safe_default_with_assumption"
  - "requires_user_policy_decision"
negative_constraints:
  - Do not ask the user a technical question to fill a completeness finding.
  - Do not add repair rounds beyond PWIZ-028's bounded acceptance, and do not hold a topic out of Ready over a recorded non-blocking open question.
  - Do not let the completeness check stand in for PWIZ-111's referee check on a risky contract.
owner_hints: [Plans/Planning_Wizard.md, Plans/Plan_To_Node_Compilation.md, Plans/Automated_Testing_System.md]
```

### PWIZ-111 - Referee Check For Risky Contracts While Planning

```yaml
plan_unit_id: PWIZ-111
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  A contract is risky when its owner has a lifecycle state machine (start, cancel, complete or similar); writes whose
  correctness depends on ordering, idempotency, restore or recovery, such as checkpoints, restore points or an event
  log (plain create, read, update and delete persistence does not count); more than one writer (fencing or leases);
  or a security or permission boundary under which the owner's rules differ by caller beyond plain authentication.
  The check runs before a topic becomes Ready, judging risk on what that topic plans, and again at final
  integration, judging risk on the integrated plan's writers and dependencies: a contract the integrated plan first
  shows to be risky, such as a shared set that two topics' writers both write, gets its first referee there; a risky
  contract whose risk properties changed gets the cases its new properties require; and a risky contract whose own
  declaration or any resolved dependency its referee or cases use changed reruns, such as a referenced owner schema
  behind a byte-identical consumer declaration. Earlier referees and cases that still match are reused; the writers
  and dependencies come from PWIZ-005's impact propagation and PWIZ-007's integration dependency computation, and the
  integration run stays within PWIZ-028's bounded review and the budget below. For each risky
  contract the topic's planning agent
  writes a referee from the owner's behaviour text, meaning its operations, states, transitions and declared failure
  results; at final integration the PWIZ-007 Overseer writes it the same way for a contract first found risky there,
  and updates one whose owner behaviour text changed. Where a contract is risky only because it has a lifecycle or
  because its rules differ by caller, its referee is two tables: a row for each state and operation, and a row for each
  caller and operation, each with its outcome and what stays unchanged. The planning agent writes the rows. A program
  checks that no pair is missing and that no two rows contradict each other, runs the tables as the owner model, and
  makes the cases from the rows. Nobody writes code or a case by hand for it. Ordering, recovery and more than one
  writer need a referee written as code. The referee is a small executable owner model whose input is a prior owner
  state plus one operation or
  event, or a short sequence of them, and whose output is the resulting state, any returned result and the observable effects, or a refusal with one of the
  contract's declared failure codes together with the state and effects that remain after it. The referee's state marks which parts survive a cut or restart. A rule whose refusal has no
  declared failure code is a PWIZ-110 finding; a declared validation code shared by several rules is enough when the validator's error path, together with the
  member for a per-member rule, names the rule, and each case records that expected identity. The rules under test are the contract's schema rules and its behavioural acceptance criteria (those with an input
  and an observable outcome), sourced separately from the referee; shape checks get an acceptance-only passing case,
  and criteria without an input and an outcome (latency gates, visual checks) keep their ATS-003 oracles. Each schema rule gets a case for each polarity the approved contract makes possible for its effective assertion,
  so that together they fail a validator that drops the rule, wherever dropping it can change the approved outcome, or rejects every valid value of the active field, and, with the contrasting control below, one that applies an if-selected assertion on a route its selector does not select (the companion's validation scenarios fix that fault set): a refusing case and a passing case that reaches and satisfies the same assertion in the same applicable branch
  or route; the passing polarity counts as impossible only on recorded code evidence that no accepted input reaches and satisfies the assertion in its branch (as with a false subschema), and the refusing polarity only on recorded code evidence of a kind the companion defines and validates (such as catching rules that always refuse every violation first, which is a named gap, a selector that guarantees the assertion, or a deletion that changes no approved outcome); where the bounded search records code evidence that no attributable refusal demonstrates the assertion's deletion, a recorded deletion witness, a payload whose whole-contract outcome changes when just that assertion is deleted, bound with its original approved outcome (accepted, or refused by an enclosing wrapper), is the rule's required test for the refusing polarity and earns deletion-detection credit, never refusal credit; any other impossible polarity needs no fixture and earns no credit, a polarity missing without that evidence or witness is a test gap, and the companion fixes the evidence kinds and the proof method; for an assertion an if selects
  the passing cases include one on each route that can accept a payload under the whole approved contract (a route the
  contract requires to accept but for which no valid case exists keeps its finding or test gap) and, wherever the contract admits one, a contrasting accepted control: an input that breaks the assertion on a route that does not select it, with any routing fields that route requires, expected to be accepted; it reuses a selector-switched refusing input where that payload is valid on the other route, and is otherwise generated separately; each behavioural acceptance criterion gets a case for each input condition it lists, asserting the outcome it
  states and carrying its state and effect assertions (a refusal only where it prescribes one, otherwise its stated resulting state or
  returned result), a mixed criterion's specified outcomes getting cases while its measured obligations keep its
  ATS-003 oracle; and each
  risk property gets its matching cases: every state-machine transition and at
  least one illegal transition from each state wherever a declared operation or sequence can produce one (a state whose
  closed transition table is total records its covered state and operation pairs instead, and an unspecified
  transition is that PWIZ-110 state-machine finding, or a design finding when the referee first meets it); a write, a cut and a reopen; for more than one writer, a stale writer after
  a fencing change where the contract fences writers, otherwise the writer orders the owner's concurrency guarantee
  requires, each with its exact stated result (for pairwise commutativity such as a set union, both orders of each
  required pair), and where a larger required family exceeds the budget, one bounded gap record names the untested set
  and the tested representatives while that coverage stays open; and for a permission boundary, a caller denied without permission where the
  contract denies the action, otherwise each caller's exact visible result (such as a filtered list). Where the contract has a schema, code also generates refusing inputs for its schema rules and credits them only as the
  search below describes; inputs that break several rules stay admissible as named-gap evidence. Each case carries its outcome (accepted with any stated result, or refused with its rule's code) and, for either
  polarity, every state and effect assertion the owner text states, such as a refusal that must leave the record,
  lifecycle and hold unchanged and append nothing, or a replay that must return the existing result without repeating
  its effect; the referee checks every assertion, and a required assertion with no observation surface is a PWIZ-110 completeness finding. When the
  referee and a rule disagree, the owner text decides: a referee that departs from the owner text is repaired, and owner
  text that lacks the check is a design finding. Design findings carry finding_level and repair_required and go through PWIZ-028's bounded round; a non-blocking one
  that remains afterwards is recorded as an open question and reaches PNC-038 as a recorded gap, a blocking one that
  remains is a typed blocker under PWIZ-006, and either reaches the user only as a plain decision when fixing it is a
  product-policy choice. A rule is a
  named gap only after a bounded isolation search, over the contract's schema rules, which are its effective validation assertions as the companion defines them: by
  default one keyword at one location, each member of a required list or other per-member constraint as its own rule, a
  not as one negative assertion whatever its subschema holds, with no per-member splitting inside it (accepted on a
  non-match, refused on a match), and an if as a selector of its then or
  else assertions rather than a rule of its own. Starting from a valid control where the contract admits one, or, where code establishes that the target admits
  no passing input, from a directly constructed negative candidate held to the same whole-contract refusal and
  attribution checks, code runs the rule's bounded candidate
  generator and binds a refusal as soon as the whole contract refuses an input because of that rule alone, as the
  companion's attribution of the validator's output shows; a wrapper error counts as that cause only when the wrapper
  refused through the rule's own failure; the rule is a named gap only when code establishes that its catching rules cover every violation of it (for example, a type restriction whose sibling enumeration admits only that type), each recorded input refused by the catching rules with their own codes and recorded; a search that ends with neither an attributable refusal, recorded impossibility evidence nor a recorded deletion
  witness leaves a test gap for the missing refusing case, carrying
  the exhausted search with its recorded inputs and codes as evidence, whose test_gap_policy PlanCompile sets from what
  is actually missing (Plans/Plan_To_Node_Compilation.md#PNC-038). An input the contract accepts through another branch, or refuses only because of an independent assertion, never
  earns refusal credit for a branch's rule, though a recorded deletion witness earns deletion-detection credit. A keyword the companion does not support ends only in a binding or a test gap, never in a named gap. The candidate generator and the coverage condition for each supported keyword, with their validation scenarios, are fixed in the companion change that Plans/Plan_To_Node_Compilation.md#PNC-038 names, together with the effective-assertion definitions, the refusal attribution for oneOf, anyOf, not and if/then/else,
  and how a per-member rule's member is read,
  and the planning check and PlanCompile use the same generators and stopping condition. Each risky contract has a budget the planning run sets,
  200 generated inputs or 10 minutes of machine time by default, whichever comes first; the required cases run first
  and count against it, and every required case left unrun at the limit, including the remaining cases of a rule the run had started, is
  listed under its rule as a test gap for PNC-038 (a writer-order family over the budget listed by its one bounded gap
  record), never as a named gap. The referee, its cases, the generated inputs, the observed outcomes, the named gaps and the test gaps are planning
  evidence. Plans/Plan_To_Node_Compilation.md#PNC-038 binds as WorkNode fixtures only the cases whose expected outcome
  the approved contract states; an observed outcome is never a fixture's expectation. The
  check runs with the models the planning run already uses plus code: it never requires an additional independent
  model, a two-reviewer proof or a technical question to the user. A contract that is not risky gets PWIZ-110's
  completeness check and PNC-038's generated fixtures.
gui_related: false
gui_classification_reason: Backend planning check; design findings reach the user only through existing plain decision cards.
depends_on: [DL-512, PWIZ-110, PWIZ-005, PWIZ-006, PWIZ-007, PWIZ-011, PWIZ-012, PWIZ-028]
unblocks: [PNC-038]
acceptance_criteria:
  - "Each risky contract is recorded with the property that made it risky; plain create, read, update and delete persistence, or plain authentication, alone does not make a contract risky."
  - "The check runs before a topic becomes Ready and again at final integration, judging risk on the integrated plan: a contract first found risky there gets its first referee, changed risk properties get their cases, and a change to the contract's own declaration or a resolved dependency its referee or cases use reruns it, a referenced owner change behind a byte-identical consumer declaration included; matching earlier referees and cases are reused."
  - "A booking that can be cancelled and shows its names only to the owner is risky by lifecycle and by caller alone. Its referee is the two tables in its plan, the program reports a missing pair, and nobody writes code or a case for it by hand."
  - "Referee inputs are a prior state plus an operation or event, or a short sequence, and the cases cover every state-machine transition with an illegal transition from each state wherever a declared operation or sequence can produce one, a total transition table recording its covered pairs instead, a write-cut-reopen case, and for writers and permissions the cases the owner's own mechanism defines (a stale fenced writer or the writer orders the owner's concurrency guarantee requires, with one bounded gap record for an untested larger family; a denied caller or each caller's exact visible result) wherever the matching property applies."
  - "Refusal codes are the contract's declared failure codes; a generated input earns refusal credit for a rule only when the whole contract refuses it because of that rule, by the companion's attribution, while multi-rule inputs remain admissible as named-gap evidence."
  - "A named gap rests on code-established coverage of the rule by its catching rules, with the recorded inputs and codes; a search that ends with neither an attributable refusal, recorded impossibility evidence nor a recorded deletion witness is a test gap, and a witness earns deletion-detection credit, never refusal credit; each member of a required list or other per-member constraint that stays per-member after the companion's attribution (not one inside a not, which is one assertion) is its own rule under the same polarity rule: its own refusal wherever that polarity is possible, otherwise its recorded evidence (recorded code evidence of a kind the companion defines (such as a named gap, a selector that guarantees the assertion, or a deletion that changes no approved outcome), or, where the bounded search records code evidence that no attributable refusal demonstrates the deletion, a recorded deletion witness whose whole-contract outcome changes when just that assertion is deleted, bound with its original approved outcome, which is then its required test); a refusal is credited to a rule only when the whole contract refuses the input because of that rule, by the companion's attribution."
  - "Every case checks its outcome and every owner-stated state and effect assertion through a declared observation surface, for either polarity."
  - "A schema rule has a case for each polarity the approved contract makes possible, its passing case reaching and satisfying the same effective assertion in the same applicable branch of the assertion, a passing case being excused only on recorded code evidence that no accepted input reaches and satisfies the assertion, and a refusing case only on code-established evidence recorded with the rule (recorded code evidence of a kind the companion defines (such as a named gap, a selector that guarantees the assertion, or a deletion that changes no approved outcome), or, where the bounded search records code evidence that no attributable refusal demonstrates the deletion, a recorded deletion witness whose whole-contract outcome changes when just that assertion is deleted, bound with its original approved outcome, which is then its required test); an assertion an if selects has a passing case on each route that can accept a payload under the whole approved contract and, wherever the contract admits one, a contrasting accepted control that still breaks it on a route that does not select it."
  - "The budget ends at whichever limit comes first, required cases run first, and every required case left unrun at the limit, including the rest of a rule whose cases were partly run (as when the budget ends between two required cases of one rule), is listed under its rule as a test gap, a writer-order family over the budget by its one bounded gap record, never as a named gap."
  - "Design findings follow PWIZ-028's bounded round; non-blocking leftovers are open questions and recorded gaps that do not hold the topic out of Ready, and a blocking leftover is a PWIZ-006 typed blocker."
  - "Referee cases cover schema rules, behavioural acceptance criteria and the cases each risk property requires;
  other criteria keep their ATS-003 oracles, and a mixed criterion's measured obligations keep its oracle while its specified outcomes get referee cases."
  - "The check needs no additional independent model, no two-reviewer proof and no technical user question."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: design_bug_escape
reasoning_tier: high
context_scope: planning_spec_checks
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Plan_To_Node_Compilation.md, Plans/Automated_Testing_System.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-512
  - "/mnt/Cursor/share/puppet-master/2026-11-23-spec-check-placement/E-ANSWERS.md (stream E: kills, controls and named gaps for the Goal/Run families; its three product findings were sequence bugs)"
  - "pm-mail 1125004841-a1d8 (pm-ea-lead, 2026-11-25): the four risk properties, and the smallest owner model a planning wizard needs"
preserved_exact_tokens:
  - "referee"
  - "named gap"
  - "test gap"
  - "lifecycle state machine"
  - "more than one writer"
  - "declared failure code"
negative_constraints:
  - Do not require an additional independent model, a two-reviewer proof or a technical user question for the referee check.
  - Do not build the referee from the rules it is tested against; build it from the owner's behaviour text.
  - Do not record a rule as a named gap without the code evidence this unit requires; an unreached or unenforced rule is a test gap or a design finding.
  - Do not count a named gap or a test gap as a passing test.
owner_hints: [Plans/Planning_Wizard.md, Plans/Plan_To_Node_Compilation.md, Plans/Automated_Testing_System.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-512, ContractName:Plans/Planning_Wizard.md#PWIZ-005, ContractName:Plans/Planning_Wizard.md#PWIZ-006, ContractName:Plans/Planning_Wizard.md#PWIZ-007, ContractName:Plans/Planning_Wizard.md#PWIZ-011, ContractName:Plans/Planning_Wizard.md#PWIZ-012, ContractName:Plans/Planning_Wizard.md#PWIZ-028, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-038

### PWIZ-112 - Acceptance Criteria Deferred To WorkNode Creation

Jared chose on 2026-11-29 (card TS-K4, answer C, "Risky ones now, the rest at build time") that a requirement whose only
acceptance criteria are placeholders gets real criteria in the plans before approval when it is risky, and at WorkNode
creation otherwise, under one rule and a list he approves by name.

```yaml
plan_unit_id: PWIZ-112
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  A PlanUnit of any unit_type whose only acceptance criteria are placeholders, such as the plan migration's
  boilerplate families (the unit is addressable through fine-grained PlanUnits; lineage, exact tokens and owner
  boundaries stay traceable; the covered source span stays lossless; no WorkNodes or NodeSeeds are created), has
  PWIZ-110's completeness finding of a requirement without acceptance criteria, and this unit calls it a requirement. A
  risky requirement, one with any of PWIZ-111's four risk properties, gets real criteria before approval. For a
  requirement that is not risky, the user may defer its criteria to WorkNode creation, and only by approving that
  requirement by name: each deferred requirement has exactly one user_approved_incomplete_item (PWIZ-012), generated
  only while its current acceptance_criteria are still the placeholder-only criteria its completeness finding recorded,
  with gap class defer_to_worknode_system. The item carries every field PWIZ-012 names: the exact artifact and span
  (the owner document, the plan_unit_id, its acceptance_criteria as the span, and the SHA-256 of the unit's
  acceptance_criteria and of its canonical_text); the reason, criteria deferred to WorkNode creation; the risk, which
  is that criteria written at WorkNode creation are checked by PWIZ-110 and PWIZ-111 but are written after approval
  rather than before it, together with the unit's risk-sort result; the approver and the approval the item comes
  from (the item names its approval, which records the approver and the decision); the downstream disposition, which is that a WorkNodeRequest drafted from the unit stays blocked under
  Plans/Plan_To_Node_Compilation.md#PNC-039; the reopen condition, WorkNodeRequest creation; and the evidence (the
  approved list's SHA-256, the unit's risk-sort record and its completeness finding). An approval binds one immutable
  list: the base commit it was taken at and, for every unit it names, the unit id and both hashes as of that base, with
  the list's SHA-256, and the decision that approves it must show that SHA-256; a decision that does not show it, such
  as an answer about deferral in general, approves nothing. Broad permission is invalid: an approval of a category, a
  count, a pattern or the remainder of a set approves nothing, an item names exactly one unit, a unit that is not on
  an approved list stays incomplete under PWIZ-012, and an item is approved only when its current hashes equal the
  ones its approval lists. An item's state is proposed until an approval names it, then approved. When the PNC-039
  successor version adds the unit's criteria, the item moves to criteria_added, recording that version and the unit's
  new acceptance_criteria hash, and it still defers the unit. An item defers its unit while its state is approved or criteria_added: the unit
  stays covered by that one user_approved_incomplete_item under PWIZ-012 and its WorkNodeRequest stays blocked under
  PNC-039. It
  becomes closed, its only terminal state, from
  criteria_added when its unit's real criteria have passed PWIZ-110, and PWIZ-111 where it applies, and
  their tests are bound under PNC-039 in every WorkNodeRequest drafted from the unit, or, from approved, for criteria written in the plan before compilation, when that plan edit's
  criteria pass those checks; the closure records the version that added the criteria, the check results and, under
  PNC-039, the test-binding receipt. It becomes lapsed, from approved or criteria_added, when the unit's
  canonical_text or acceptance_criteria change in any other way, or when PWIZ-111 finds the unit risky at a topic's Ready check or at final integration, the lapse
  recording which; a lapsed item returns to approved only through a new approval that names it with the unit's
  current hashes. A lapsed or proposed item defers nothing, so its unit is incomplete under PWIZ-012. A gap marker, a
  recorded open question, a risk-sort result or a decision card's option text carries no approval authority
  (PWIZ-110); only an approved item does. Before a topic becomes Ready, the PWIZ-006 audit closes the completeness
  finding with a closure row that names the current approved item, which carries the open obligation to PNC-039;
  final integration and certification recheck that the item is still approved, and a lapsed item reopens the
  finding. This repository's own Plans keep their deferral list as Plans/deferred_acceptance_criteria_registry.json,
  typed by Plans/deferred_acceptance_criteria_registry.schema.json, with each approval recorded beside the items it
  names.

  Open question (owner): PWIZ-112 and PNC-039 require test binding in every WorkNodeRequest drafted from a split unit,
  and PNC-039 requires closure to record each request's binding receipt. The registry schema gives
  closure.test_binding_receipt_ref a single string for test-binding evidence, and the checker resolves that string
  to one passing JSON evidence file when an evidence root is supplied. Should that field point to one evidence record
  that references each request's receipt, or should the registry and checker carry the receipt references directly?
gui_related: false
gui_classification_reason: Backend planning gate; the user approves the deferral list through a plain decision card.
depends_on: [PWIZ-012, PWIZ-110, PWIZ-111]
unblocks: [PNC-039]
acceptance_criteria:
  - "Every approved item names exactly one unit, carries every PWIZ-012 field with the reason criteria deferred to WorkNode creation, the reopen condition WorkNodeRequest creation and gap class defer_to_worknode_system, and records hashes that match both its unit's current canonical_text and acceptance_criteria and the ones its approval lists; an approved or criteria_added item whose unit changed other than by the successor version's criteria or closure, or that PWIZ-111 later finds risky, is lapsed, and a lapsed or proposed item defers nothing."
  - "An approval lists its base commit, each unit id with both hashes and the list's SHA-256, and a decision that does not show that SHA-256 approves nothing; an item closes only when its unit's real criteria passed PWIZ-110 (and PWIZ-111 where it applies) and, under PNC-039, their tests are bound, the closure recording the version, the check results and the binding receipt; the topic audit closes the completeness finding only by naming a current approved item, and final integration and certification recheck it."
  - "A requirement whose only acceptance criteria are placeholders passes PWIZ-012's zero-incomplete gate only through a current approved item; an approval of a category, count, pattern or remainder, a gap marker, a recorded open question, a risk-sort result or a card's option text approves nothing."
  - "No requirement with any of PWIZ-111's four risk properties is on a deferral list, an item is generated only while its unit's acceptance_criteria are still the placeholder-only ones its completeness finding recorded, and an approval records its approver and the decision it came from."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-deferred-criteria-check.py
risk_class: spec_gap_escape
reasoning_tier: high
context_scope: planning_spec_checks
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Plan_To_Node_Compilation.md, Plans/deferred_acceptance_criteria_registry.json, Plans/deferred_acceptance_criteria_registry.schema.json, scripts/pm-deferred-criteria-check.py]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Jared, card TS-K4, 2026-11-29 19:40Z: C, Risky ones now, the rest at build time (/mnt/Cursor/share/puppet-master/2026-11-28-thin-spec-fix/card-ts-k4.json)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/thin-spec-scan-20261126/step2/COUNT.md (kind 4, a requirement without a way to check it)"
preserved_exact_tokens:
  - "user_approved_incomplete_item"
  - "criteria deferred to WorkNode creation"
  - "WorkNodeRequest creation"
  - "defer_to_worknode_system"
  - "Broad permission is invalid"
negative_constraints:
  - Do not defer the criteria of a risky requirement.
  - Do not treat an approval of a category, count, pattern or remainder, a gap marker or a card's option text as the approval of an item.
  - Do not let a lapsed or proposed item keep its unit deferred.
owner_hints: [Plans/Planning_Wizard.md, Plans/Plan_To_Node_Compilation.md]
```

ContractRef: ContractName:Plans/Planning_Wizard.md#PWIZ-012, ContractName:Plans/Planning_Wizard.md#PWIZ-110, ContractName:Plans/Planning_Wizard.md#PWIZ-111, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-039

## Build practices owner addendum (DL-2615, 2026-12-02)

On 2026-12-02, Jared asked Puppet Master to use that day's research on build practices "for users out of the box". He said that "All of these changes will also need to be baked in the planning wizard flow". He then asked for the planning flow to include the verification practices too, saying "Most of it gets used from the start." Plans/Decision_Log.md#DL-2615 records his words. These units cover the Planning Wizard's part of items A1 to A13 in the build practices handoff and all six testing stages. They say what the wizard asks, what it records and which defaults it uses for software Puppet Master builds for a user. PWIZ-123 defines the plan's verification section. From the first draft, that section says what the user's project will be checked against and how. Each unit names the owner documents for the machinery that runs its checks. These units apply to plans the Planning Wizard writes. This repository's own Plans are outside their scope. The units create no WorkNodes, NodeSeeds, executable queues or implementation files.

### PWIZ-113 - The User's Words, The Restated Goal, And Acceptance Items Through The Real Surface

```yaml
plan_unit_id: PWIZ-113
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The PlanningRun keeps the user's request in the user's exact words. It stores the text of each request message,
  imported document or handoff seed unchanged, with its source identity and SHA-256. Planning records point to that
  preserved text. The same text supplied by chat and by import has the same preserved text and hash. Only the source
  identity differs.

  Each sentence of the user's words has a number and one account: the requirements it ended in, the term it defines,
  the later words that replaced it, or why it binds nothing. Only later words of the user replace a sentence of the
  user. A program numbers the sentences; a list item or a table row counts as one. This covers everything the user says
  until Approve And Build, in a request, an answer, a correction or beside an approval. An answer is kept with the
  question it answers. Words said after the PRD is approved enter the plan as a planning answer or an amendment under
  PWIZ-005. The program lists each sentence without an account, and such a sentence keeps the plan from Approve And
  Build. Plan review shows the user the sentences that later words replaced, each with those words, and the sentences
  that bind nothing, each with its reason.

  A wish about how everything is built, such as no comments or no packages from outside, becomes a decision that names
  no unit, with the wish's own words as its text, also when it is only a part of a sentence. So it stands in every
  packet (Plans/Plan_To_Node_Compilation.md#PNC-042). Its sentence keeps one of the accounts above and never counts as
  binding nothing. Where the wish asks for more than a default rule of the plan does, such as that of PWIZ-121, the
  wish holds.

  The plan opens with the user's words. Just below them, one or two plain lines state what the PlanningRun takes the
  goal to be and how the user will know it is done. These lines are visible from the plan's first topic onward. They
  ask the user nothing and require no acknowledgment. A user correction to these lines counts as a user planning
  answer under PWIZ-004 and PWIZ-005.

  Every acceptance criterion in a plan the Planning Wizard writes is an acceptance item with a stable ID and four
  labelled parts. Action: State what a user does through the product's real surface. For work with no screen, name the
  command, call or file its user uses. Result: State what the user sees when the product works and how a broken build
  differs. Second look: Read the result in a way that only the promised behaviour can satisfy. For example, read the
  value again after closing and reopening the product, in a fresh session or profile, or through another surface.
  Where the item promises a saved value, the check must fail if the build keeps the value only in a cache or shows
  success without a saved record. For a result the product does not save, such as a conversion, the second look reads
  the result again through another call or surface that only the promised behaviour can satisfy. Still works: State
  what else must keep working.

  For a bug item, put the steps from the report in Action. In Result, describe what the user sees after the fix and
  name the symptom the check shows on the unfixed build. If an item covers work with nothing a user can see, such as a
  refactor, say so in Action. Use Result to say what behaviour must stay the same and Second look to read that
  behaviour a second way. For an item that claims speed, name the workload and measure in Result. PWIZ-120 says how to
  measure it.

  Under PWIZ-110, an item missing Action, Result or Second look counts as a requirement without acceptance criteria.
  The topic's planning agent writes the missing part from the text and evidence for the requirement. The agent puts it
  to the user as a plain decision only if its expected result is a product policy choice and there is no safe
  inference. A missing Still works line is a note from the PWIZ-006 Auditor and never blocks the topic. When PWIZ-111
  tests an item as a behavioural acceptance criterion, Action is the input. Result and Second look together give the
  observable outcome, including the assertions about state and effects. An item that claims speed or a visual match
  keeps its ATS-003 oracle, as PWIZ-111 specifies for criteria without an input and an outcome. If the user deferred a
  requirement's criteria under PWIZ-112, it gets its four-part items when Plans/Plan_To_Node_Compilation.md#PNC-039
  writes them.
gui_related: false
gui_classification_reason: The restated goal and the acceptance items appear in the existing plan preview and plan review; no new control or GUI state.
depends_on: [DL-2615, PWIZ-001, PWIZ-004, PWIZ-005, PWIZ-006, PWIZ-110, PWIZ-111, PWIZ-112]
unblocks: [PWIZ-114, PWIZ-117, PWIZ-120, PWIZ-124]
acceptance_criteria:
  - "Each request message, imported document and handoff seed is stored unchanged with its source identity and SHA-256, and the same text given by chat and by import has equal preserved text and hash, differing only in source identity."
  - "A wish said in the chat, in an answer or beside an approval has one account: the requirements it ended in, the term it defines, the later words that replaced it, or the reason why it binds nothing; plan review shows the last two kinds, each with those words or that reason. A program lists a sentence without an account, and the plan does not reach Approve And Build with one."
  - "The user asks for a list the desk can read and later says that nobody reads it there. The first sentence names the later words as what replaced it and ends in no requirement. A later sentence that only adds a column leaves the first one's requirement as it is."
  - "The user asks in one sentence for a list of the orders, a form and no comments in the code. The sentence ends in the requirements of the list and the form, and the plan also holds the decision 'no comments in the code', which names no unit, so the packets of the list and of the form both have it. Wrong: the sentence counts as built because the list and the form work, and no builder reads that part as a rule. 'No pictures on the list' is about one page: it ends in that page's requirement, and no such decision is made."
  - "The plan opens with the user's words followed by one or two lines restating the goal and how the user will know it is done; the lines ask nothing, and a user correction to them is recorded as a planning answer."
  - "Every acceptance item in a plan the Planning Wizard writes has an id and its Action, Result and Second look parts; a missing part is a PWIZ-110 finding that the planning agent repairs, reaching the user only when the expected result is a product-policy choice, and a missing Still works line is a non-blocking note."
  - "A bug item's Action is the report's steps and its Result names the symptom shown on the unfixed build; an item with no user-visible behaviour says so and names the behaviour that must stay the same."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: spec_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/PRD_Builder.md, Plans/Plan_To_Node_Compilation.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A2 and 'For the planning wizard flow'; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rules 1 and 8; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
  - "Second reading of the plan stack, 2026-12-23, point 4 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/panel-2/RULINGS-programs.md)"
  - "Second reading of plan change B, 2026-12-23, point 13 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/change-b/read-2/RULINGS-2.md)"
preserved_exact_tokens:
  - "Action:"
  - "Result:"
  - "Second look:"
  - "Still works:"
  - "acceptance item"
negative_constraints:
  - Do not replace the user's words with a paraphrase in any planning record.
  - Do not ask the user to confirm the restated goal before planning continues.
  - Do not hold a topic out of Ready over a missing Still works line.
  - Do not read this unit as requiring this repository's own Plans to be rewritten into the four-part form.
owner_hints: [Plans/Planning_Wizard.md, Plans/PRD_Builder.md, Plans/Plan_To_Node_Compilation.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-004, ContractName:Plans/Planning_Wizard.md#PWIZ-005, ContractName:Plans/Planning_Wizard.md#PWIZ-110, ContractName:Plans/Planning_Wizard.md#PWIZ-111, ContractName:Plans/Planning_Wizard.md#PWIZ-112, ContractName:Plans/Planning_Wizard.md#PWIZ-121, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-042

### PWIZ-114 - One Journey Across The Units Of Work Of A Feature

```yaml
plan_unit_id: PWIZ-114
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  A user feature is a capability named in the user's words or in the Approved PRD Pack. If the plan splits a feature's
  work across more than one unit of work, it includes one journey. The journey covers the main thing a user does that
  needs those units to work together. It is an acceptance item with its own ID and all four parts from PWIZ-113. It
  names each unit it crosses and, for traceability, the requirements those units deliver. A feature built in one unit
  of work has no separate journey, however many requirements it has. Its own acceptance items are its proof. PWIZ-110
  checks the journey like any other acceptance item. At final integration, the Final Plan Pack audit under PWIZ-007
  and PWIZ-011 confirms that each feature split across more than one unit has exactly one journey and that every unit
  and requirement it names exists in the plan.

  The journey's check is accepted with the feature's other checks before any unit it crosses is built. When the
  surface needs a driver unit under PWIZ-117, that unit comes first and proves the driver. It holds only the driver's
  items, so no journey crosses it, and the journey's acceptance is complete after it
  (Plans/Plan_To_Node_Compilation.md#PNC-043). The journey follows PWIZ-124's sequence for its kind. A journey through
  new behaviour fails on the
  unchanged build. A journey through behaviour that must stay the same, as when existing work is split into units for
  a refactor, passes on the unchanged build and fails on a copy broken on purpose. While the journey crosses more than
  one compiled unit, it counts for the feature only on a run against the build that joins all of the units it crosses,
  so it is part of no individual unit's completion. That run is the independent replay PWIZ-125 requires before the
  feature is done. What counts is the compiled units the feature ends up in. If compilation splits the work of a
  feature that the plan put in one unit across more than one compiled unit, that feature needs a journey under this
  rule, written and accepted before those units are built. If compilation merges a feature's units into one compiled
  unit, its journey stays an accepted check of that unit, with its assertions unchanged, and is part of that unit's
  completion like any other check of it; it needs no separate replay under PWIZ-125. The session that
  drafts the requests writes a journey the split makes necessary, only from steps the feature's accepted items already
  hold, so the user is not asked again (Plans/Plan_To_Node_Compilation.md#PNC-015).
  Plans/Plan_To_Node_Compilation.md owns how every journey is bound to compiled units of work.
gui_related: false
gui_classification_reason: The journey is one more acceptance item in the existing plan preview and plan review.
depends_on: [DL-2615, PWIZ-007, PWIZ-011, PWIZ-110, PWIZ-113]
unblocks: [PWIZ-124, PWIZ-125]
acceptance_criteria:
  - "Every feature whose work the plan splits across more than one unit of work has exactly one journey with an id, the four PWIZ-113 parts, the units it crosses and the requirements they deliver, and every unit and requirement it names exists in the plan."
  - "A feature built in one unit of work, which compilation does not split, has no separate journey, however many requirements it has; a feature that compilation splits across more than one compiled unit gets a journey before those units are built; and a feature whose units compilation merges into one keeps its journey as an accepted check of that unit, with its assertions unchanged."
  - "A journey's check is accepted with the feature's other checks after any driver unit it needs and before any unit it crosses is built, follows PWIZ-124's sequence for new or unchanged behaviour, and, while it crosses more than one compiled unit, is part of no single unit's own completion; a journey that compilation merged into one unit is part of that unit's completion and needs no separate replay."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: spec_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Plan_To_Node_Compilation.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A items A2 and A6; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rule 6; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "journey"
negative_constraints:
  - Do not write more than one journey for a feature, and do not write one for a feature built in one unit of work.
owner_hints: [Plans/Planning_Wizard.md, Plans/Plan_To_Node_Compilation.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-113, ContractName:Plans/Planning_Wizard.md#PWIZ-124, ContractName:Plans/Planning_Wizard.md#PWIZ-125, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-015, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-043

### PWIZ-115 - Technical Questions Stay Off The User's Cards, And A Small Trial Settles A Plan-Shaping Unknown

```yaml
plan_unit_id: PWIZ-115
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The planning run settles technical choices without asking the user to make them. This covers how to build the work,
  which library, pattern or test to use, the layout in PWIZ-118 and any silencing switch in PWIZ-119. As PWIZ-004 and
  PWIZ-012 require, the planning run uses evidence, research, a trial or a safe default with a recorded assumption. A
  risky choice (PWIZ-012) follows the existing card policy in PWIZ-004, PWIZ-006 and PWIZ-012's
  requires_user_risk_acceptance. The card puts the choice to the user as a plain
  decision even if it also has a technical side.

  A technical unknown shapes the plan if its answer would change which requirements or units exist, their order, a
  data shape or the surface a check uses. The topic's planning agent uses the smallest throwaway trial that can answer
  it without arguing the point or asking the user. The trial runs in a scratch workspace the planning run owns outside
  the user's project. It follows the project's command and network permission policy, uses the models the planning run
  already uses and starts no additional agent. The default limit is 10 minutes of machine time. The trial never writes
  to the user's project, uses the user's credentials or accounts, spends money or causes an effect outside its
  workspace. If a trial would need any of these, the trial does not run. The unknown follows the card policy above or
  becomes a typed blocker.

  Beside the choice, the plan records what ran, where it ran, what came out and which choice the trial settled. This
  record is planning evidence. Once the result is recorded, the trial's code is deleted. It never becomes product
  code, a unit's surface or a reused test. If an unknown would leave the plan's shape the same, choose what is easiest
  to undo and record it as safe_default_with_assumption. If a trial cannot answer within its budget, the plan does not
  freeze the units the unknown shapes on a guess. It chooses a design that works under either answer, records the
  unknown with that choice and gives it a PWIZ-012 class of defer_to_plan_compile or defer_to_worknode_system. A
  deferral never leaves an incomplete item in the plan; the only incomplete item PWIZ-012 permits is a
  user_approved_incomplete_item. If no choice can be made, record a typed infrastructure blocker. The unknown never
  becomes a question for the user.

  The Testing topic of PWIZ-009 follows this rule. The project's existing commands, frameworks and environments come
  from the project-context snapshot (PWIZ-008), Test Capability Discovery, a trial or a recorded assumption, and never
  from a question to the user. The topic asks the user only for what only the user can give or decide, such as a
  credential, an account or a service the user runs, an exclusion, or a manual check the user requires, under the card
  policy above. A fact that none of these sources can supply becomes a typed blocker.
gui_related: false
gui_classification_reason: Trials run in the background as planning evidence; the user sees only existing plain decision cards.
depends_on: [DL-2615, PWIZ-004, PWIZ-006, PWIZ-008, PWIZ-012]
unblocks: [PWIZ-116, PWIZ-118, PWIZ-119]
acceptance_criteria:
  - "No card the user sees asks a technical choice; a risky choice (PWIZ-012) reaches the user as a plain decision under the existing card policy."
  - "How somebody gets in again after a forgotten password touches security: the user is asked. Which library sends the mail is not asked. Wrong: the way back in is settled silently, because it looks technical."
  - "For a technical unknown that changes the plan's shape, the plan records either the trial that settled it (what ran, in a planning-owned scratch workspace outside the user's project and within its budget, what came out and the choice it settled) or, when no admissible trial could answer it, its disposition: a design that works under either answer, recorded with a PWIZ-012 deferral class, or a typed blocker; no unit the unknown shapes is frozen on a guess."
  - "No trial is planned that would write to the user's project, use the user's credentials or accounts, spend money or cause an outside effect, and no trial's code appears in any unit's surfaces."
  - "An unknown that does not change the plan's shape is recorded as safe_default_with_assumption, never as a user question, and no deferral leaves an incomplete item other than a user_approved_incomplete_item."
  - "The Testing topic takes existing commands, frameworks and environments from discovery, a trial or an assumption, and asks the user only for what only the user can give or decide."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: spec_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Permissions_System.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A2; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rule 7; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "throwaway trial"
  - "safe_default_with_assumption"
negative_constraints:
  - Do not ask the user a technical question, and do not turn an unanswered technical unknown into one.
  - Do not let a trial write to the user's project, keep its code, or start an additional agent.
  - Do not run a trial for an unknown that would not change the plan's shape.
owner_hints: [Plans/Planning_Wizard.md, Plans/Permissions_System.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-004, ContractName:Plans/Planning_Wizard.md#PWIZ-012

### PWIZ-116 - Exploratory Output Never Becomes An Accepted Requirement By Itself

```yaml
plan_unit_id: PWIZ-116
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The output of an exploratory pass is planning evidence. It cannot by itself become an accepted requirement. This
  includes Wonderer's leads, Grill Me's widened questions, Back Seat Driver's advisory notes, excerpts from research
  and scouts, and anything a trial under PWIZ-115 notices beyond the question it answered. SCA-001 to SCA-025 own when
  Scout starts, what it may read and what it returns.

  A requirement, acceptance item or scope item can enter the plan only from a source named by PWIZ-012. The allowed
  sources are the Approved PRD Pack, a user planning answer, an accepted Planning Amendment, a repository fact, a
  reference artifact, an explicit system policy and a recorded assumption. A lead that adds to or widens what the
  product does is a choice about product direction. The controller either records that the lead was not taken or puts
  it to the user as a plain decision through the PWIZ-005 rules for routing material decisions. The lead becomes a
  requirement only on the user's answer. If a lead changes only how an existing requirement is met, the planning run
  settles it as a technical choice under PWIZ-115. It adds no requirement.

  The PWIZ-006 Auditor and the Final Plan Pack audit treat a requirement supported only by exploratory output as an
  unsupported claim under PWIZ-012. To repair it, remove the requirement or route it to the user. The lead alone can
  never keep the requirement in the plan.
gui_related: false
gui_classification_reason: Leads reach the user only through the existing plain decision cards and the start-flow options already specified.
depends_on: [DL-2615, PWIZ-005, PWIZ-006, PWIZ-012, PWIZ-115]
unblocks: []
acceptance_criteria:
  - "A requirement, acceptance item or scope item whose only source lineage is exploratory output fails the PWIZ-006 audit as an unsupported claim and is removed or routed to the user."
  - "A lead that adds or widens product behaviour becomes a requirement only on a recorded user answer; otherwise it is recorded as not taken."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: owner_drift
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/PRD_Builder.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A2; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
preserved_exact_tokens:
  - "unsupported claim"
negative_constraints:
  - Do not promote an exploratory lead to a requirement, acceptance item or scope item without a source PWIZ-012 names.
  - Do not ask the user about a lead that changes only how an existing requirement is met.
owner_hints: [Plans/Planning_Wizard.md, Plans/PRD_Builder.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-005, ContractName:Plans/Planning_Wizard.md#PWIZ-012

### PWIZ-117 - Screen Checks Wait For The Capability Probe, And Unreachable Stays Unreachable

```yaml
plan_unit_id: PWIZ-117
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Before the plan can promise a check through a screen surface, the capability probe for that surface must pass on the
  user's project. A screen surface can be a web page, desktop window, mobile app or device. The probe uses Test
  Capability Discovery and the Test Harness Probe under Plans/Automated_Testing_System.md#ATS-002.
  Plans/Automated_Testing_System.md owns the driver proof. For that proof, the driver starts a known build of the
  project on a throwaway profile with its own port and data and performs one real user action through the surface.

  The plan records one of three states for each surface its acceptance items need. A view the product keeps outside
  automation on purpose, such as a protected sign-in window under Plans/Automated_Testing_System.md#ATS-004, is not a
  missing driver. Its items are checked at the permitted handoff into that view and the return from it, as PWIZ-124
  says.

  Passed. The plan cites a current probe receipt under ATS-010 and a current record of the driver's one-time proof
  described under the next state, and may promise checks on the surface. An existing driver without such a record is
  not yet available, and its unit proves it. The Planning Wizard never starts a probe that would change the user's
  project. A surface that can be proven only by changing the project is not yet available.

  Not yet available. The project has no build or no driver for the surface yet, as in a new product, or the only way
  to prove its existing driver would change the user's project. The feature's first unit of work makes the driver, or
  proves the existing one, and has its own acceptance items. It holds nothing else. It waits for the setup unit of
  PWIZ-134 where the plan has one. When a new product has no build that starts, not even one from that setup unit, the
  driver unit also makes the smallest build the driver can start. That build shows nothing the user asked for, so no
  journey crosses the unit. The driver must start the exact build on a throwaway
  profile with its own port and data. It must refuse a wrong build, instance or account and say which is wrong. It
  must perform one real user action. It offers the operations the project needs, such as doing an action, capturing
  what is seen and reading state, and it reuses the project's own tools, adding only what is missing. It keeps what
  was seen where cleanup does not remove it, and it removes only what it started. The unit's own acceptance items
  prove the driver once, end to end: a fresh session given only one map entry does that flow through the driver; the
  evidence is still there after cleanup; a deliberately wrong target is refused; and, where the project can run two
  copies at once, two runs share no port, profile or data, and tearing one down leaves the other able to finish its
  action. Every other check on that surface depends on this unit and counts as accepted only after this unit has proved
  the driver. Plans/Plan_To_Node_Compilation.md#PNC-043 says which part of that acceptance comes before any unit is
  built.

  Unreachable. The plan records the reason, such as a missing simulator, display or configured back end, or a required
  tool the user declined to install, under Plans/Automated_Testing_System.md#ATS-007. The plan records each acceptance
  item that needs the surface as not run, with no planned passing evidence. When the work runs, the test capability
  blocker in ATS-004 keeps it blocked under ATS-027 unless the user approves a testing_policy_override under ATS-005
  that names exactly those items. With that approval, once the rest of the work is done, the affected work is marked
  completed_with_approved_verification_exception as ATS-005 requires, and those items are never passed. If the surface
  becomes reachable first, their checks run on the ordinary path and decide them. If the work is cancelled, it is
  reported as cancelled under ATS-027 and those items stay without passing evidence. A check on another surface, such
  as a command-line smoke test or a unit test, cannot satisfy an item that needs a screen surface.

  For every user feature the work touches, the plan names the feature-map entry the work adds or corrects and the
  driver command that entry needs. The entry says how a user reaches the flow, how the driver does it, what to expect
  and which problems are already known. The project's own map and driver files sit beside its checks. Naming those
  files in the plan allows them under the PWIZ-121 document rule. Only flows the work touches can add to the map.
  Plans/Automated_Testing_System.md owns the driver and the map runtime. The Planning Wizard only records the states,
  entries and dependencies.
gui_related: false
gui_classification_reason: Capability states and map entries appear in the existing Testing topic and plan review.
depends_on: [DL-2615, PWIZ-008, PWIZ-009, PWIZ-113]
unblocks: [PWIZ-123, PWIZ-124, PWIZ-125, PWIZ-128]
acceptance_criteria:
  - "Each surface an acceptance item needs is recorded as passed with a current probe receipt and a current record of the driver's one-time proof, not yet available with a driver unit that every other check on it depends on and is accepted after, or unreachable with its reason; a view kept outside automation on purpose is checked at its permitted handoff and return; the Planning Wizard starts no probe that would change the user's project."
  - "A driver unit's own acceptance items cover starting the exact build on a throwaway profile, refusing a wrong target, one real user action, a fresh session doing one flow from one map entry, evidence kept after cleanup, and, where the project can run two copies, two runs that share no port, profile or data."
  - "An acceptance item whose surface is unreachable is recorded as not run with no planned passing evidence; its work stays blocked, which is never a final state, until its surface becomes reachable and its check runs on the ordinary path, the work is cancelled and reported as cancelled, or, under an approved testing_policy_override naming the item, the rest of the work is done and the work is marked completed_with_approved_verification_exception under ATS-005; the not-run record is kept, the item is never passed under the exception or on cancellation, and after the surface becomes reachable only the item's own check result can show it working."
  - "A check through another surface never satisfies an item on a screen surface."
  - "The plan names the feature-map entry and driver command each touched feature adds or corrects, and names no map entry for an untouched flow."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A1; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rule 4; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "Test Harness Probe"
  - "testing_policy_override"
  - "completed_with_approved_verification_exception"
  - "not run"
negative_constraints:
  - Do not promise a check on a screen surface whose probe has not passed, except through a driver unit it depends on.
  - Do not count an unreachable surface's items as passed, and do not let a check on another surface stand in for them.
  - Do not build the driver or map runtime in the Planning Wizard.
owner_hints: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Automated_Testing_System.md#ATS-002, ContractName:Plans/Automated_Testing_System.md#ATS-004, ContractName:Plans/Automated_Testing_System.md#ATS-005, ContractName:Plans/Automated_Testing_System.md#ATS-027, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-043

### PWIZ-118 - Feature Folders And Walls, Only Where The Layout Applies

```yaml
plan_unit_id: PWIZ-118
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The layout applies only to a product with more than one feature and a part that must stay fast, such as a screen
  that draws or a worker that must answer quickly. A part must stay fast when the user's words or an acceptance item
  promise it, or when it goes on drawing or answering while other work runs. A page that only shows content and sends
  forms is no such part. The layout does not apply to a handful of scripts or a simple
  command-line tool. In those cases the plan records why it does not apply and plans no feature folders or walls. The
  planning run determines whether the layout applies from the project-context snapshot in PWIZ-008 and the plan's
  requirements. If the evidence cannot tell whether a named part must stay fast, the planning run asks only that plain
  product question. It never asks the user to choose the layout, as PWIZ-115 requires.

  Where the layout applies, the plan calls for each feature's code to live in one folder. The product registers
  features the way its own framework does. Only if the product has no such way does it discover features by reserved
  file names, and then a missing piece or a name used twice fails the build with a message. Adding a feature adds a
  folder without editing a shared list.

  The plan names the walls that protect the parts that must stay fast. For each piece of saved or shared state, it
  names the one writer that owns it. Every other part reads the state and sends requests to the owner. The plan names
  a shared place that holds only the types and contracts both sides of a wall use and imports from neither side. Both
  sides may import from that shared place, and an import into it from either side fails the build with a message
  naming the right owner. Nothing may be imported across a wall, directly or through another file, "not even types",
  and a crossing fails the build with a message naming where the thing belongs. Each wall's check ships with one
  example crossing that must fail and one legal neighbour that must pass, and the plan names both. Where the product
  says heavy work runs away from the part that draws, the plan names which actions must have their handlers run away
  from it. For each such action, one check drives the action and observes where its handler ran: a handler placed on
  the drawing part on purpose must fail it, and an allowed call across the wall must still pass. The plan calls for
  hot paths to be marked in their file names, with a check that bans there the slow things the language lets it catch,
  such as a blocking file read in a drawing path, and for strict compiler and type-checker settings. It applies the
  project's effective comment rule from PWIZ-121, with the comment check on unless the user turned the rule off for
  the project.

  Each unit of work names the place it owns: its feature folder where the layout applies, and otherwise the
  directories or files it changes or creates. Units that can be built side by side own no file in common (PWIZ-156). A unit that changes no project file, such as one that proves an existing
  driver under PWIZ-117, names the part of the project it verifies. Where the layout does not apply, the plan adds no
  folder for the layout's sake. A unit that needs something across a wall says so and names its legal way: the shared
  place, or a request at run time. A crossing is never an import, and the plan grants no exception to a wall. A new
  product's first unit sets up the layout and, unless the user turned the comment rule off, the comment check. In an
  existing product, the layout applies only to new features and features the work touches. Old code moves only in a
  unit of its own, planned when a failing example shows why. A folder alone proves nothing about speed. Measure any
  claim that something got faster as PWIZ-120 specifies. The gates for user projects in Plans/Progression_Gates.md own
  the checks that enforce the walls. The Planning Wizard records the layout those checks enforce.
gui_related: false
gui_classification_reason: The layout is planning output shown in the existing plan review; the only user question uses the existing plain decision cards.
depends_on: [DL-2615, PWIZ-008, PWIZ-115]
unblocks: [PWIZ-121, PWIZ-122]
acceptance_criteria:
  - "A plan for a product without more than one feature and a part that must stay fast records that the layout does not apply, with its reason, and plans no feature folders or walls."
  - "Where the layout applies, the plan names each feature's folder and its registration, with a build failure and message for a missing piece or a name used twice where features are found by reserved file names, the walls and what they protect, one writer per piece of saved or shared state, the shared place, which holds only types and contracts and imports from neither side, the hot paths with a check banning the slow things the language lets it catch there, strict compiler and type-checker settings and the project's effective comment rule."
  - "Each wall in the plan names one crossing example that must fail and one legal neighbour that must pass, and each action whose handler must run away from the drawing part has a check that observes where its handler ran."
  - "A unit that needs something across a wall names its legal way, the shared place or a request at run time; no import across a wall and no exception to a wall is planned."
  - "In an existing product the layout covers only new and touched features, and old code moves only in a unit of its own with a failing example."
  - "Every unit of work names the place it owns: its feature folder where the layout applies, otherwise the directories or files it changes or creates, or, for a unit that changes no project file, the part of the project it verifies."
  - "The user is asked at most whether a named part must stay fast, and only when the evidence cannot tell; never about the layout."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: owner_drift
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A4; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rule 9; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "feature folder"
  - "not even types"
negative_constraints:
  - Do not plan feature folders or walls for a product the layout does not apply to.
  - Do not plan moving untouched old code into feature folders.
  - Do not ask the user a layout question.
  - Do not plan an import across a wall or grant an exception to one.
owner_hints: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-008, ContractName:Plans/Planning_Wizard.md#PWIZ-115

### PWIZ-119 - The Frozen Plan Lists Every Required Silencing Switch, And Every Builder Change Is Audited Against It

```yaml
plan_unit_id: PWIZ-119
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  A silencing switch is a line or setting that turns off or lowers a check, skips a test or marks a test as expected
  to fail. Examples are lint suppressions, type-checker ignores, allowances for compiler warnings, test skips and
  markers for expected failures. A formatter switch such as // prettier-ignore is not a silencing switch.

  Before Approve And Build, the plan lists every silencing switch it requires, so each is in the ApprovedPlanPack. For
  each switch, the list gives the line or setting, the check it silences, its unit of work, its file or path, the
  scope inside that file or path, and why the silenced rule is wrong at that place. A switch of any kind is admissible
  only where the rule it silences is faulty, pedantic or style-only at that place. The list freezes with the
  ApprovedPlanPack and changes only in a successor version of the plan. A plan that requires no switches records an
  empty list.

  Each unit names the switches listed for its places. Naming a switch in the plan admits nothing by itself. Before the
  build, the session that accepts checks under PWIZ-124, never the builder, approves a listed switch only when the
  rule it silences is faulty, pedantic or style-only at that place. It refuses a switch that hides a real fault, such
  as an unawaited save. The unit then changes before it is built: the refused switch leaves the unit through a
  successor version of the plan, and the code is fixed instead. The gate fails a change that carries a switch its unit
  does not name or that was not approved. During the build, a builder adds a switch only when it sees no other way and
  names the line, the check it silences and why. The same session must approve it by the same test, and the builder
  cannot approve it alone. On a refusal the line comes out and the code is fixed. An approved switch is recorded with
  the unit, with its check and place. It does not change the frozen list, and the feature's summary names it. The
  gates for user projects in Plans/Progression_Gates.md own that gate. The planning run never plans a switch to make a
  planned check pass.

  Before test receipts are accepted, a deterministic check, not a model, audits every change a builder makes against
  the frozen plan. A change fails the audit when it edits a protected test harness or test helper or any other file a
  check is judged by, weakens or skips an assertion, turns off an error check, or adds a silencing switch, unless the
  session that accepts checks under
  PWIZ-124, never its builder, approved it: before the build for a change the frozen plan named with the check it
  affects and its place, or during the build. A change the plan named but that session did not approve still fails. A
  change that alters what an accepted check proves goes through that acceptance again. The plan names the protected
  test harnesses and helpers: the files that the accepted checks of PWIZ-124 run through. The other files a check is
  judged by, such as a lint setting, a list of old faults or an expected picture, stand in no list of the plan:
  Plans/Progression_Gates.md#PG-063 pair 3 names them for every project. The gates for user projects
  in Plans/Progression_Gates.md own this audit (PG-062).

  For an existing project, the planning run records switches found during project discovery as existing and shows them
  in plan review. It does not remove them on a guess or count them as switches the plan requires.
gui_related: false
gui_classification_reason: The switch list is planning output shown in the existing plan review.
depends_on: [DL-2615, PWIZ-008, PWIZ-010, PWIZ-115]
unblocks: [PWIZ-121, PWIZ-123]
acceptance_criteria:
  - "Every silencing switch the plan requires is listed before Approve And Build with its line or setting, the check it silences, its unit, file or path and scope, and why the silenced rule is wrong at that place, and the list is frozen with the ApprovedPlanPack; a plan with none records an empty list."
  - "Each unit of work names the switches the list gives for its places; the plan states that naming a switch admits nothing by itself, that the session that accepts checks approves a listed switch before the build only when the silenced rule is faulty, pedantic or style-only at that place and refuses one that hides a real fault, that the gate fails a change carrying a switch its unit does not name or that was not approved, and that a switch asked for during the build is admitted only with that session's yes by the same test, never by its builder alone."
  - "The plan names the protected test harnesses and helpers and states that every builder change is audited before test receipts are accepted, failing on an edit to them or to any other file a check is judged by (PG-063 pair 3), a weakened or skipped assertion, a disabled error check or a silencing switch, unless the session that accepts checks approved it, before the build for a change the frozen plan named or during the build."
  - "A builder loosens a rule in the project's lint setting so that its own change passes. The plan names no such edit and the audit fails the change. Wrong: it passes because the setting is neither a test harness nor a test helper. The same edit passes with the yes of the session that accepts checks, and a change of ordinary code needs none."
  - "A formatter switch is not listed as a silencing switch, and switches already present in an existing project are recorded as existing and not counted as required by this plan."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A7; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4c, the bullet on switches; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "silencing switch"
negative_constraints:
  - Do not plan a silencing switch to make a planned check pass.
  - Do not let the switch list change after approval except through a successor plan version.
  - Do not remove switches already in an existing project on a guess.
owner_hints: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-010

### PWIZ-120 - Test Depth Follows The Risk Sort And The Item's Claim, Never A Default

```yaml
plan_unit_id: PWIZ-120
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Every acceptance item gets the check described by its four parts under PWIZ-113. Heavier testing applies only when a
  requirement's risk or an acceptance item's claim calls for it. The plan records, for every requirement, which kinds
  of heavier testing apply and what triggers each one. A requirement with no trigger gets none.

  A requirement that adds or changes a parser, or changes in any way the data the product saves or exchanges, gets
  property-based and fuzz checks with generated inputs. Such a change includes, for example, a new format, changed
  saved values, as in a migration, a change to how values are translated on the way in or out, and a change to which
  records an existing surface returns or accepts, such as a date filter whose end date becomes exclusive. The generated
  inputs run inside the item's one check, after its Action, from a recorded start value and within PWIZ-111's budget.
  The session that accepts checks refuses a check that needs them and has none. An item that
  promises a restyle or move "looks the same" gets an exact picture match. Freeze the viewport, theme, data, scale and
  fonts, and check the real consumers of the changed styles too.

  For a speed claim, first measure the unchanged build's own variation. Report a difference within that variation as
  inconclusive. Measure both builds in alternating runs on the same workload and count the work each finishes. Accept
  a comparison only when both builds completed equal work; a run that completed less is reported as such, never as
  faster. Report the measures that stayed the same too.

  A promise about order, concurrency or retries that the plan names as costly to get wrong, such as a retry that
  must never give two owners, gets the check that Plans/Automated_Testing_System.md#ATS-403 gives its kind: a
  deterministic replay for one known order, and a bounded model check for every order or for something that must
  always get finished. The plan records which kind the promise is and, for a model, its bounds, fairness and
  assumptions. Pair the model check or replay with a real counterexample test on the code. Show a retry check
  failing on a variant broken on purpose and committing once on the fix.

  A bug item needs proof on the same path before and after the fix. Show the symptom on the unfixed build with the
  failing input. Repeat that only if the symptom comes and goes or the first look was unclear. Add a failing
  regression test before making the fix and show the same input passing after the fix.

  PWIZ-111 sorts contracts by four risk properties and defines the referee cases. This unit adds no default depth to a
  requirement the sort and the claims leave alone. Visual and motion proof uses Puppet Master's native
  TestCaptureService with the producer that Plans/Automated_Testing_System.md#ATS-035 allows for the surface, such as
  BrowserRuntimeService for a web project (ATS-004) or a device producer for a mobile app. A user project's own
  external test suite may attach artifacts but never becomes a second Puppet Master browser owner. Visual and motion
  evidence pins the commit, target, raw media, action timing, cadence and derived frames. A wrong window, dropped
  frames or proof from a trace alone fails a visual claim.

  Plans/Automated_Testing_System.md owns the test strategy in ATS-003. It and
  Plans/Test_Capture_and_Motion_Evidence.md own the machinery. The Planning Wizard records the triggers and the kinds
  of testing they call for.
gui_related: false
gui_classification_reason: The test depth per requirement is planning output shown in the existing Testing topic and plan review.
depends_on: [DL-2615, PWIZ-009, PWIZ-111, PWIZ-113]
unblocks: [PWIZ-122, PWIZ-123]
acceptance_criteria:
  - "Each requirement records the heavier testing kinds that apply, each with its trigger, and a requirement with no trigger records none."
  - "Generated inputs are planned for a requirement that adds or changes a parser or changes in any way the data the product saves or exchanges, including which records an existing surface returns or accepts, not only its format, its saved values or its translation."
  - "A speed claim's plan measures the unchanged build's own variation first, alternates the builds with completed work counted on both, accepts a comparison only when both completed equal work, and reports unchanged measures; a bug item's plan shows the symptom with its failing input before the fix, adds a failing regression test first and reruns the same input after."
  - "A bounded model check or deterministic replay is planned only for a promise about order, concurrency or retries the plan names as costly to get wrong. A promise about every order gets a model with its bounds, fairness and assumptions, never one replay."
  - "Visual and motion proof names TestCaptureService with a producer ATS-035 allows for the surface."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Test_Capture_and_Motion_Evidence.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A9; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rule 1; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "looks the same"
  - "BrowserRuntimeService"
  - "TestCaptureService"
negative_constraints:
  - Do not add heavier testing to a requirement that no risk property or claim calls for.
  - Do not plan a project-wide default test depth.
owner_hints: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Test_Capture_and_Motion_Evidence.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-111, ContractName:Plans/Automated_Testing_System.md#ATS-003, ContractName:Plans/Automated_Testing_System.md#ATS-004, ContractName:Plans/Automated_Testing_System.md#ATS-035

### PWIZ-121 - No Comments And No Unasked Documents By Default, And Plans Kept In Puppet Master Storage

```yaml
plan_unit_id: PWIZ-121
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Every project and every plan starts with two default rules for what Puppet Master builds. The plan gives both rules
  to every unit of work, so a builder who sees only its own unit still has them. Plans/Plan_To_Node_Compilation.md
  owns how a compiled unit carries the rules.

  Code Puppet Master writes for the user's project carries no comments except five kept kinds. The first is a legal or
  license header, kept whole; a one-line copyright notice counts as one. The second explains behaviour that is hard to
  see from the code and that an external dependency, platform, vendor or protocol forces on the project. Keep it only
  if the project cannot change that constraint and the comment includes an http or https link to a source outside the
  repository. Only the dependency's, platform's, vendor's or protocol's own page, an RFC, or an issue in someone
  else's tracker counts as outside. A link to a file of the repository, or to the project's own issues or pull
  requests, does not count, because a quirk tracked in the project's own tracker is the project's own code. The third
  is a formatter switch such as // prettier-ignore. A lint suppression is a silencing switch under PWIZ-119 and stays
  only when the silenced rule is faulty, pedantic or style-only there and it was approved as PWIZ-119 says. The fourth
  is a doc comment defining a public API contract. Keep it only inside the paths the project declares as its published
  API. The fifth links to an issue or RFC that explains a constraint the code cannot express. Keep it only with that
  outside link. Of a comment kept for its link, only the sentence that carries the link stays, so the constraint and
  its link are written as one sentence; a second sentence beside it is an ordinary comment. A surprise in the
  project's own code is never a kept kind: the code changes until it needs no comment. Drop a comment when it is
  unclear whether one of the kept kinds applies.

  These are not comments, so the rule leaves them in place: it keeps the first line that names the interpreter,
  switches for a linter, type checker, compiler or build, the marker on generated code, and a license header the
  license requires. It also leaves text the program prints, text inside strings, and settings and data files in place.
  A docstring counts as a comment unless the program prints it or it is one of the kept kinds. Third-party code and
  the output of a code generator are left alone. Put what a comment would have said into a name, a type, a test or a
  check. When the user asks for existing comments to be removed, an old comment about behaviour forced from outside
  stays only if its outside link can be added and the constraint and its link written as one sentence. Each rule a
  removed comment carried is listed and stays open until it becomes a name, a type, a test or a check. Such a cleanup
  is done only when a listing of the whole scope the user asked to clean shows nothing more to remove and no code file
  in that scope is left unchecked or skipped. A file the comment check cannot read is reported as not checked, never
  as clean.

  The second rule covers documents. Create a README, notes, a summary, a design, a changelog or any other document
  file in the user's project only when it is a feature-map entry or driver file the unit adds or corrects under
  PWIZ-117, or a document the user's request asks for as part of the product. Create that requested document. Each
  unit of work names every document it adds to the user's repository, and the plan names no other kind; a planner
  never adds a document on its own. The document check fails a change that adds a document its unit does not name.
  Puppet Master's own planning and run records, such as plan drafts, review reports and handoffs, are never named as
  product files.

  The comment rule is on by default. Jared's answer to option A on card WF14 lets the user loosen it for one project
  in either of two ways. They can declare paths for the project's published API, which allows doc comments on public
  functions only inside those paths. They can also turn the comment rule off for that project. The plan records the
  rule that applies to the project and any such paths the user declared. While the rule is on and no such paths are
  declared, no public API doc comment is kept. When the user turns the rule off for a project, its comment check does
  not run on that project. Plans/Settings_System.md owns the setting for the user's choice. The planning run reads it
  and never loosens the rule on its own. The gates for user projects in Plans/Progression_Gates.md own the comment and
  document checks on the code Puppet Master writes.

  Plans stay in Puppet Master's storage. PWIZ-010 and Plans/Project_Output_Artifacts.md, which owns the Project Plan
  Package, say how to keep the Topic Plan Drafts, the Final Plan Pack and the ApprovedPlanPack. A unit of work does
  not name a plan document as a product file. A plan document is committed into the user's code repository only if the
  user asks for it as part of the product, such as an exported plan they want in the repository.
gui_related: false
gui_classification_reason: The effective rules appear in the existing plan review; the loosening control belongs to Plans/Settings_System.md.
depends_on: [DL-2615, PWIZ-010, PWIZ-117, PWIZ-118, PWIZ-119]
unblocks: []
acceptance_criteria:
  - "Every plan records the effective comment rule (the default, public-function doc comments allowed inside declared published-API paths, or off) and the document rule, and the default for a project with no user choice is the full comment rule."
  - "Every unit of work names each document it adds to the user's repository; each named document is a feature-map entry or driver file under PWIZ-117 or a document the user's request asks for as part of the product, and no plan document is named as a product file unless the user asked for it as part of the product."
  - "Under the default rule a docstring the program does not print counts as a comment."
  - "The planning run never loosens the comment rule without the user's recorded setting."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: owner_drift
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Settings_System.md, Plans/Progression_Gates.md, Plans/Project_Output_Artifacts.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A11 and Jared's decision on card WF14; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, sections 2, 4c and 4d rule 11; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
  - "/mnt/Cursor/agent-reports/v1/writers/windows.workflow-talk/cards/windows.workflow-talk--WF14.json (withdrawn with Jared's answer); SHA-256 4f96a5ea8442fcab861406870e79e8319b43dfdb0efe69acb48c901d7eed0b7d"
preserved_exact_tokens:
  - "kept kinds"
  - "// prettier-ignore"
  - "published API"
  - "WF14"
negative_constraints:
  - Do not plan a comment outside the project's effective comment rule, and do not keep one when unsure whether a kept kind applies.
  - Do not create a document nobody asked for, and do not refuse one the user asks for.
  - Do not loosen the comment rule without the user's setting for that project.
  - Do not name a plan document as a product file unless the user asked for it.
owner_hints: [Plans/Planning_Wizard.md, Plans/Settings_System.md, Plans/Progression_Gates.md, Plans/Project_Output_Artifacts.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-010, ContractName:Plans/Planning_Wizard.md#PWIZ-119

### PWIZ-122 - Heavy Practices Stay Off By Default

```yaml
plan_unit_id: PWIZ-122
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The planning run leaves heavy practices out by default and never adds any on its own. This covers a swarm of agents
  fuzzing a build, rival builds competing in an arena, and landing or merging because nobody objected within a set
  time. It also covers loading a large bundle of skills into the user's agents, requiring a formal proof or a full
  video pass for every small change, adding a bot, dashboard, watcher or store for running the work, using an
  integration branch per feature, and moving untouched old code into new folders.

  A small task gets a lean brief and the cheapest proof that matches its risk under PWIZ-120. If the user asks for one
  of the testing practices for named work, the plan records the user's choice and its cost. The plan never calls for
  landing work without an approval the project requires.
gui_related: false
gui_classification_reason: Planning default only; no new control or GUI state.
depends_on: [DL-2615, PWIZ-118, PWIZ-120]
unblocks: []
acceptance_criteria:
  - "A plan for a small task names none of the listed practices, including a new bot, dashboard, watcher or store for running the work and an integration branch per feature, unless the user asked for one for named work, which the plan records as the user's choice."
  - "No plan lands or merges work past an approval the project requires."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: owner_drift
reasoning_tier: standard
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A13 and 'What was left out, and why'; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 12, the research of 2026-12-02; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "cheapest proof"
negative_constraints:
  - Do not add a listed heavy practice to a plan unless the user asked for it for named work.
  - Do not plan landing or merging past a required approval.
owner_hints: [Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-120

### PWIZ-123 - The Plan Says How The Project Will Be Checked, In Six Testing Stages

```yaml
plan_unit_id: PWIZ-123
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Every plan the Planning Wizard writes includes a verification section from its first draft. It says what the user's
  project will be checked against and how, in six testing stages. Each stage names the records it uses and the owner
  document for the machinery that runs it.

  Stage 1 covers the driver and the feature map. It uses the capability states, driver unit and map entries from
  PWIZ-117. Plans/Automated_Testing_System.md owns the machinery for this stage. The stage applies whenever an
  acceptance item needs a surface the project must drive.

  Stage 2 covers the independent replay. It uses the journey replay in PWIZ-125 and runs under the gates for user
  projects in Plans/Progression_Gates.md. It applies whenever a feature's work ends up in more than one compiled unit
  of work, whether the plan or compilation split it, and so has a journey under PWIZ-114 that no single unit's
  completion includes. A feature whose units compilation merges into one keeps its journey as a check of that unit,
  and Stage 2 does not apply to it.

  Stage 3 keeps people from weakening the tests. It uses the frozen list of every silencing switch and the audit of
  every builder change under PWIZ-119, and the protection for accepted checks under PWIZ-124. The gates for user
  projects in Plans/Progression_Gates.md own this stage. It always applies.

  Stage 4 requires blocking findings to carry evidence under PWIZ-126. This stage is for the Auditor defined in
  Plans/Models_System.md and the gates for user projects in Plans/Progression_Gates.md. It always applies.

  Stage 5 adds heavier testing according to risk. It uses the triggers and kinds of testing in PWIZ-120, with
  machinery owned by Plans/Automated_Testing_System.md and Plans/Test_Capture_and_Motion_Evidence.md. It applies only
  where PWIZ-120 records a trigger.

  Stage 6 covers proof before and after bug fixes. It uses the bug items from PWIZ-113 and PWIZ-120 under the loop in
  PWIZ-124. Plans/Automated_Testing_System.md and Plans/Executor_Protocol.md own the machinery. This stage applies
  only to bug items.

  The verification section says whether each stage applies to the plan and gives the reason either way. The loop for
  each unit, with one accepted check per item under PWIZ-124, and honest results under PWIZ-128 always apply. The
  section gets its content from the plan's records and the project-context snapshot in PWIZ-008. It asks the user
  nothing. The ApprovedPlanPack carries it with the plan's testing requirements under PWIZ-010. The user sees it in
  the Testing topic under PWIZ-009.
gui_related: false
gui_classification_reason: The verification section is planning output shown in the existing Testing topic and plan review.
depends_on: [DL-2615, PWIZ-008, PWIZ-009, PWIZ-010, PWIZ-117, PWIZ-119, PWIZ-120]
unblocks: [PWIZ-124, PWIZ-125, PWIZ-126, PWIZ-127, PWIZ-128]
acceptance_criteria:
  - "Every plan has a verification section with all six stages, each naming the plan records it uses, its owner document, and whether it applies with the reason."
  - "Stages 3 and 4 always apply; Stage 1 applies exactly where an acceptance item needs a driven surface, Stage 2 exactly where a feature's journey crosses more than one compiled unit, Stage 5 exactly where a PWIZ-120 trigger is recorded and Stage 6 exactly for bug items."
  - "Building the section asks the user nothing."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Progression_Gates.md, Plans/Test_Capture_and_Motion_Evidence.md, Plans/Executor_Protocol.md, Plans/Models_System.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A, 'The six testing stages'; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
preserved_exact_tokens:
  - "verification section"
  - "six testing stages"
negative_constraints:
  - Do not leave a stage out of the verification section; a stage that does not apply says so with its reason.
  - Do not ask the user anything to build the verification section.
owner_hints: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-009, ContractName:Plans/Planning_Wizard.md#PWIZ-010

### PWIZ-124 - One Check Per Item, Accepted Before The Build: Fail First, Build, Pass, Then The Second Look

```yaml
plan_unit_id: PWIZ-124
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The plan states the loop every unit of work follows and the rules for accepting every check. Each acceptance item
  records whether it covers behaviour that changes or behaviour that must stay the same.

  Each acceptance item, including a journey under PWIZ-114, has exactly one check. The check carries the item's ID.
  For behaviour that changes, write the item's check first from the requirement and use the product's real surface.
  The check must fail on the unchanged build for the right reason. On a surface that is new to the project, the driver
  unit of PWIZ-117 comes first and proves the driver with its own acceptance items. Every other check on that surface
  first shows that the driver reaches the intended target, so that it fails because the behaviour is missing, not
  because nothing starts. For behaviour that must stay the same, the check must first pass on the unchanged build and
  must be shown to fail on a copy broken on purpose. Then build the change, run the same check again and verify both
  Result and Second look.

  The plan divides the work into units small enough that each can be checked on its own. For each acceptance item, the
  plan records what its check needs: the check's id, taken from the item's id, so that two items keep separate proof
  even when their observed values match; the real surface named by the item's Action, never unit tests alone; the
  inputs; the expected result, from the item's Result and Second look; and the evidence the check must leave.
  Plans/Plan_To_Node_Compilation.md binds these records into compiled units of work, with the command that runs each
  check, the one driver entry each unit needs and the place each unit owns under PWIZ-118.

  A session that did not write the check must accept it before the build. To accept it, confirm that it performs the
  item's Action through the real surface and takes its Second look. The expected result must come from the item's
  Result and Second look without reading the code or using an observed outcome. The check must be able to fail when
  the behaviour is wrong. Having no check is better than having one that cannot fail. The plan gives these rules with
  the acceptance items, so whoever writes a check writes it to pass them. Each check is accepted before the unit it
  proves is built. This includes the driver unit's own checks under PWIZ-117, which prove the driver inside that unit.
  On a surface that needs a driver unit, the acceptance of the other units' checks that use the driver, including a
  journey, is complete after the driver unit has proved it. The recording recipe for screen work and any journey
  checks are
  accepted with the other checks. Before the build, the same session also approves or refuses each silencing switch
  the plan lists, under PWIZ-119. Once a check is accepted, a builder cannot edit, replace or weaken it alone. A
  replacement, or any change that alters what an accepted check proves, including a change to a harness or helper it
  runs through, goes through the same acceptance. Plans/Plan_To_Node_Compilation.md#PNC-043 says who writes the checks,
  when each part of the acceptance happens and how a refusal travels back. Plans/Plan_To_Node_Compilation.md#PNC-044
  says what a
  builder sees of a check: what it looks for and how it ended, never its source.

  Use the real surface for the product. For a screen, use its real controls. For a back end, use its public API. Where
  the item promises saved state, cause that state through the product's real surface, such as a write through the API
  or an event the service records by itself, and read the saved state back through the API. Where the product offers
  no way to read that state, show it through an outcome its users can observe that only the saved state explains, such
  as a job delivered again that sends no second email while a new job still sends one. Do either after a restart where
  the item promises that the state survives one. Where it promises a result that is not saved, such as a conversion,
  check that result through the API. For a command-line tool, check its exit status, output and effects on files. For
  a library, use the contract its consumers use. A check that only looks inside the code or uses a stand-in for the
  thing under test never counts for an item a user can see. When the project has no way yet to perform the action,
  build the driver first under PWIZ-117. A stand-in never substitutes for the driver.

  Mark a unit of work as screen work if it has an acceptance item seen on a screen. Give it a recording recipe written
  before the build. The recipe first confirms that it is on the intended build and a throwaway profile. In one capture
  it performs Action, asserts in code that Result was reached and Second look holds, and films every affected view and
  state at 60 fps, the motion cadence that Plans/Test_Capture_and_Motion_Evidence.md requests. It makes frame sheets
  that show every frame of the film, with none picked out or dropped, and names the film, sheets and assertion results
  together. A fresh session that did not build the unit makes the capture and follows the accepted recipe without
  editing it. A view the product keeps outside automation on purpose, such as a protected sign-in window under
  Plans/Automated_Testing_System.md#ATS-004, is never driven or filmed. The recipe films the handoff into it and the
  return from it, and the check proves only that permitted boundary, as Plans/Plan_To_Node_Compilation.md#PNC-038
  binds for an action only a person may take. Refuse a recipe that only films or lacks either the build and profile
  confirmation or the assertions in code. Screen evidence counts only if the film, every frame sheet and the passing
  assertions come from that single capture at the candidate commit and its effective cadence is confirmed at 60 fps.
  When the target cannot film at that rate, the item follows the missing-capability decision of PWIZ-117 instead of
  counting a slower film.

  Plans/Automated_Testing_System.md owns the test oracle policy and test binding. It,
  Plans/Test_Capture_and_Motion_Evidence.md, Plans/Executor_Protocol.md and the gates for user projects in
  Plans/Progression_Gates.md own the machinery. Plans/Plan_To_Node_Compilation.md owns how a compiled unit binds its
  checks. The Planning Wizard records each item's kind, its one check, the recording recipes and the rules above.
gui_related: false
gui_classification_reason: The loop, each item's kind, its check and its recording recipe are planning output shown in the existing plan review.
depends_on: [DL-2615, PWIZ-113, PWIZ-114, PWIZ-117, PWIZ-123]
unblocks: [PWIZ-128]
acceptance_criteria:
  - "Every acceptance item records whether its behaviour changes or must stay the same and has exactly one check, which carries the item's id."
  - "For each acceptance item the plan records the check's id from the item's id, the surface the item's Action names, the inputs, the expected result from its Result and Second look, and the evidence the check must leave."
  - "The plan states that a changes item's check fails first on the unchanged build for the right reason, that on a new surface the driver unit comes first and every other check first shows the driver reaches the target, and that a stays-the-same item's check passes on the unchanged build and fails on a copy broken on purpose, before the change is built and both Result and Second look are verified."
  - "The plan states the rules a check is accepted by before the unit it proves is built, by a session that did not write it: the Action through the real surface, an expected result stated from the Result and Second look without reading the code, the Second look taken, and the ability to fail; a driver unit's own checks are accepted before that unit is built, and checks of other units that use its driver, including a journey, after that unit has proved it; recording recipes and journey checks are accepted with the others; the same session approves or refuses each listed silencing switch before the build; and a replacement or any change to what an accepted check proves goes through the same acceptance."
  - "Every unit with an item seen on a screen carries a recording recipe written before the build that confirms the build and a throwaway profile, then in one capture does the Action, asserts the Result and Second look in code, films every affected view and state at 60 fps, and makes frame sheets of every frame; a view kept outside automation on purpose, such as a protected sign-in window, is never driven or filmed, and its handoff and return are filmed instead; a fresh session that did not build the unit runs the recipe unchanged, and a recipe that only films is refused."
  - "No item a user can see is planned with a check that only looks inside the code or uses a stand-in for the thing under test."
  - "A back-end item that promises saved state is checked by causing that state through the product's real surface, such as a write through the public API or an event the service records by itself, and reading the saved state back through the API, or, where the product offers no way to read that state, through an outcome its users can observe that only the saved state explains, after a restart where the item promises that it survives one; one that promises a result the product does not save is checked through that API."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Test_Capture_and_Motion_Evidence.md, Plans/Executor_Protocol.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A5; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rules 2, 3 and 6; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
  - "/mnt/Cursor/share/t3-code/2026-12-02-build-practices-research/wording-2-cards.md, cards/plan-form.md, cards/check-rules.md, cards/layout.md and cards/acceptor.md; SHA-256 2d6f2ddd00c61b7665c455954168c3aa2b29f4d7e43d4397a17d08b82c603ae1"
preserved_exact_tokens:
  - "copy broken on purpose"
  - "recording recipe"
  - "throwaway profile"
negative_constraints:
  - Do not plan a check for an item a user can see that only looks inside the code or uses a stand-in.
  - Do not plan a changes item's check that is not shown failing first, or a stays-the-same item's check that is not shown failing on a broken copy.
  - Do not plan more than one check for an acceptance item, or a check that does not carry its item's id.
  - Do not accept a recording recipe that only films.
owner_hints: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Test_Capture_and_Motion_Evidence.md, Plans/Executor_Protocol.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-113, ContractName:Plans/Planning_Wizard.md#PWIZ-114, ContractName:Plans/Planning_Wizard.md#PWIZ-117, ContractName:Plans/Planning_Wizard.md#PWIZ-118, ContractName:Plans/Automated_Testing_System.md#ATS-004, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-038, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-043, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-044

### PWIZ-125 - Someone Else Replays The Journey Before The Feature Is Done

```yaml
plan_unit_id: PWIZ-125
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The plan requires an independent replay before any feature whose journey under PWIZ-114 crosses more than one
  compiled unit of work is marked done. A journey that compilation merged into one compiled unit is an ordinary check
  of that unit and needs no separate replay. A fresh agent session that built none of the feature's units replays its
  journey on the exact joined build under final review, identified by its commit, or by the fixed identity PWIZ-128
  gives a project that is not under Git. The replay runs before the final review's reviewers read, and it runs again
  after any later change to that build, such as a fix. The replay covers the roles, failure paths, retries and timing
  the plan names for that feature. If the plan names none of those, the replay covers the journey's own Action, Result
  and Second look. The builders' own checks and passing unit checks alone cannot satisfy the replay requirement.

  If only one model is available, a fresh session of that model replays the journey after the builders finish. The
  feature's summary says that the verifier used the same model. When a capability the replay needs is truly
  unavailable, follow Puppet Master's existing decision for that case in PWIZ-117,
  Plans/Automated_Testing_System.md#ATS-004 and #ATS-005. A replay that could not run cannot show the feature is done.

  The plan lists what the replay covers for each feature. The replay runs under the gates for user projects in
  Plans/Progression_Gates.md, with the verifier and Auditor roles defined in Plans/Models_System.md. The Planning
  Wizard records only what the replay covers and what it takes for the feature to be done.
gui_related: false
gui_classification_reason: The done condition and what the replay covers are planning output shown in the existing plan review.
depends_on: [DL-2615, PWIZ-114, PWIZ-117, PWIZ-123]
unblocks: []
acceptance_criteria:
  - "Every feature whose journey crosses more than one compiled unit has a done condition that requires a replay of the journey, by a fresh session that built none of its units, on the exact joined build under final review, before that review's reviewers read, and again after any later change to that build, covering the roles, failure paths, retries and timing the plan names, or the journey's own parts when none are named; a journey that compilation merged into one unit needs no separate replay."
  - "With one model available the plan allows a fresh session of that model after the builders finish and requires the summary to say so; a replay that could not run never makes the feature done."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md, Plans/Models_System.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A6; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rule 6; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "independent replay"
  - "joined build"
negative_constraints:
  - Do not let the builders' own checks or green unit checks alone make a feature whose journey crosses more than one compiled unit done.
  - Do not report a feature done on a replay that could not run.
owner_hints: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md, Plans/Models_System.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-114, ContractName:Plans/Automated_Testing_System.md#ATS-004, ContractName:Plans/Automated_Testing_System.md#ATS-005

### PWIZ-126 - A Blocking Finding Carries Its Evidence

```yaml
plan_unit_id: PWIZ-126
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  A finding can block only if it carries one of three kinds of evidence. A run gives the steps or command, the input,
  what happened and what should have happened. A film frame from the reviewed commit gives its frame number and frame
  sheet. The lines of the change are enough when a check was silenced or weakened, when a written rule was broken, or
  when causing the harm on purpose would be unsafe.

  Whoever judges findings decides whether the evidence shows the consequence. A command whose output shows nothing
  about the fault is not evidence. A blocking claim without evidence never starts a repair round. Findings about
  style, naming or structure and unproven what-ifs are listed once and never block. A fault older than the commit the
  work started from, that no acceptance item and no journey needs, is listed once, does not block and starts no work
  by itself. A failed acceptance item or journey stays open whatever its cause, old code included.

  The plan records this rule for the build. The Auditor's blocking findings on the user's project follow the three
  kinds of evidence under the Auditor role in Plans/Models_System.md. The gates for user projects in
  Plans/Progression_Gates.md own the check that the evidence is present.

  The Planning Wizard's audits follow the same rule under PWIZ-006, PWIZ-110, PWIZ-111 and the bounded review of
  PWIZ-028. A blocking finding on plan text concerns a broken written rule. It quotes the plan words at issue and
  gives the case that goes wrong. A technical doubt names the trial that would settle it under PWIZ-115. A finding
  made by code gives its check's output as the evidence from a run. A finding without its evidence is recorded as an
  open question under PWIZ-028 and does not block.
gui_related: false
gui_classification_reason: Findings reach the user only through the existing plan review and plain decision cards.
depends_on: [DL-2615, PWIZ-006, PWIZ-028, PWIZ-110, PWIZ-111, PWIZ-115, PWIZ-123]
unblocks: []
acceptance_criteria:
  - "Every blocking finding, in the Planning Wizard's audits and in the build rule the plan records, carries a run, a film frame at the reviewed commit, or the lines of the change; one without evidence does not start a repair round and is recorded as an open question."
  - "A blocking finding on plan text quotes the plan words and gives the case that goes wrong, and a technical doubt names the trial that would settle it."
  - "Style, naming, structure and unproven what-ifs are listed once and never block, and an old fault that no acceptance item and no journey needs is listed once and does not block, while a failed item or journey stays open whatever its cause."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: review_quality_drift
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Models_System.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A8; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rule 5; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "film frame"
  - "lines of the change"
negative_constraints:
  - Do not start a repair round from a blocking claim without evidence.
  - Do not let style, naming, structure or an unproven what-if block.
owner_hints: [Plans/Planning_Wizard.md, Plans/Models_System.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-006, ContractName:Plans/Planning_Wizard.md#PWIZ-028

### PWIZ-127 - A Repeated Mistake Climbs To A Stronger Guard

```yaml
plan_unit_id: PWIZ-127
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The plan says how to handle mistakes that recur during the build. The Planning Wizard asks the user nothing and sets
  nothing for this rule.

  When the same mistake occurs across attempts, use the first safeguard in this order that can enforce the fix.
  Removing the wrong path comes first, followed by using a type. A build or gate check comes next, then a test. A
  written rule such as a line in AGENTS.md comes last. Show each new safeguard failing on the actual earlier mistake
  and passing on a legal neighbour. Delete the line of the written rule it replaces. After a milestone, a cleanup pass
  brings the duplicate patterns the work created back to one path.

  Plans/Executor_Protocol.md owns the machinery for recognising repeated failure signatures.
  Plans/agent-rules-context.md owns the machinery for promoting learnings.
gui_related: false
gui_classification_reason: Plan statement only; no question, setting or GUI state.
depends_on: [DL-2615, PWIZ-123]
unblocks: []
acceptance_criteria:
  - "The plan states the guard order for a repeated mistake, that each new guard fails on the real earlier mistake and passes on a legal neighbour, and that the replaced rule line is deleted."
  - "The Planning Wizard asks no question and sets no setting for this unit."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: owner_drift
reasoning_tier: standard
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Executor_Protocol.md, Plans/agent-rules-context.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A10; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.4, section 4d rule 10; SHA-256 9c1c3fe951b2935e15586f576c098e3a1a1847e631f7870ffb0c5768b5ec0246"
preserved_exact_tokens:
  - "legal neighbour"
negative_constraints:
  - Do not add a written rule where a removed path, a type, a check or a test can hold the fix.
  - Do not ask the user about this unit or add a setting for it.
owner_hints: [Plans/Planning_Wizard.md, Plans/Executor_Protocol.md, Plans/agent-rules-context.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Executor_Protocol.md#EP-102

### PWIZ-128 - Honest Results

```yaml
plan_unit_id: PWIZ-128
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The plan says how to report results. The Planning Wizard asks the user nothing and sets nothing for this rule.
  Skipped never counts as passed. Failed, cancelled and inconclusive stay separate. Blocked is never a final state.
  Keep the raw evidence and anything made from it, such as frame sheets, and tie both to the exact commit. A project
  that is not under Git may stay that way (Plans/FileSafe.md#F2-190). For such a project, every commit these
  build-practice units name means a fixed identity of the exact source and build that were tested, such as their
  hashes. Classify drift in the test harness or its selectors separately from bugs in the product. Give the user one
  plain summary of what was done and what came out.

  Report an acceptance item as shown working only from the result of the check with its ID under PWIZ-124, run at the
  reported commit. State what was done, what was seen and where the proof is kept. The plan's expected text and a
  gate's overall pass cannot show that an item worked. An item whose check did not run is not shown, and a feature
  with such an item is not done. Two items whose checks pass with the same observed value are each shown working from
  their own check; a matching value never merges them. If an item is taken out after approval, list it with the user
  decision or accepted Planning Amendment that removed it and count it as skipped. For a unit with several items,
  judge each item on its own evidence. A spot check never closes a batch.

  A check recorded in the plan as not run under PWIZ-117 is reported as not run, and it never counts as passed. The
  check's own outcome and the work's current state are reported separately. Work that waits only on a check that
  cannot run is reported as blocked. An approved testing_policy_override that names the item does not complete the
  work by itself. Once the rest of the work is done, its other checks have run and its acceptance dispositions are
  recorded, the affected work is marked completed_with_approved_verification_exception, as
  Plans/Automated_Testing_System.md#ATS-005 requires. The item is then not shown working, its check keeps its own
  outcome, such as not run, and the feature's summary lists it. If the surface becomes reachable first, the check runs
  on the ordinary path and its own result decides the item. If the work is cancelled, it is reported as cancelled and
  the item as not shown working. A Goal-bound Workflow reports its own exception decision under
  Plans/Executor_Protocol.md#EP-1120. The verification section under PWIZ-123 uses these terms for results.

  Plans/Automated_Testing_System.md (ATS-005, ATS-026 and ATS-027), Plans/Executor_Protocol.md (EP-012, EP-101 and
  EP-1120), Plans/Test_Capture_and_Motion_Evidence.md and the gates for user projects in Plans/Progression_Gates.md
  own these rules.
gui_related: false
gui_classification_reason: Plan statement only; no question, setting or GUI state.
depends_on: [DL-2615, PWIZ-117, PWIZ-123, PWIZ-124]
unblocks: []
acceptance_criteria:
  - "The plan states that skipped never counts as passed, that failed, cancelled and inconclusive stay separate, that blocked is never final, that raw and derived evidence are kept and tied to the exact commit, or for a project not under Git to a fixed identity of the tested source and build, and that harness or selector drift is classified apart from product bugs."
  - "Each acceptance item is reported shown working only from its own check's result at the reported commit, an item whose check did not run is not shown, and a feature with such an item is not done."
  - "A check recorded as not run is reported as not run and never as passed, and the work's state is reported apart from it; work waiting only on that check is blocked; an approved testing_policy_override alone does not complete it; the affected work is marked completed_with_approved_verification_exception under ATS-005 only once the rest of the work is done; a check whose surface becomes reachable runs on the ordinary path; cancelled work is reported as cancelled with the item not shown working; the Planning Wizard asks no question and sets no setting for this unit."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: standard
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Executor_Protocol.md, Plans/Test_Capture_and_Motion_Evidence.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A12; SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
preserved_exact_tokens:
  - "Skipped never counts as passed"
negative_constraints:
  - Do not report a skipped or not-run check as passed.
  - Do not ask the user about this unit or add a setting for it.
owner_hints: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md, Plans/Executor_Protocol.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Automated_Testing_System.md#ATS-026, ContractName:Plans/Automated_Testing_System.md#ATS-027, ContractName:Plans/Executor_Protocol.md#EP-012, ContractName:Plans/Executor_Protocol.md#EP-101, ContractName:Plans/Executor_Protocol.md#EP-1120, ContractName:Plans/Automated_Testing_System.md#ATS-005, ContractName:Plans/FileSafe.md#F2-190

## Review order for big work addendum (DL-2616, 2026-12-03)

On the evening of 2026-12-02, Jared set the order of the last review for big work in his agent process and added "And I want to make sure nits dont block us." He then chose that the plans the Planning Wizard writes for users carry the same order, by roles, and wrote "The user can specify what models review for these rounds." On 2026-12-04 he chose on card WF21 that the reviewer that finds a lot reads big work once and a different reviewer confirms that its findings were fixed. On 2026-12-16 he limited the review of each piece of work to three rounds in all, across every version and fix, and on 2026-12-19 he dropped the requirement for any one reviewing model. Plans/Decision_Log.md#DL-2616 records his words. This unit adds that order, within his limit, to the verification the plan records under DL-2615. The only earlier change is that the replay of PWIZ-125 and PG-062 no longer runs for a fresh start of the final review, since the final review never starts over.

### PWIZ-129 - Review Limits And The Order Of A Feature Review

```yaml
plan_unit_id: PWIZ-129
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  This unit owns the review limits of every feature the user asks PM to build, big or small, and
  Plans/Models_System.md#MS-110 and the build surfaces refer to it. Each feature gets at most three review rounds in
  all, counted for the feature the user asked for from its first build until it is accepted. Every substantive read
  that judges the work counts: the reads of its units, each Auditor audit and re-audit under MS-110, the wide read,
  the better-way read, each confirmation of a fix and the final review. A judgment of the work's merits is a review
  read whatever it is called, even when it is run or named as QA or a test. A fix, a successor version of the plan, a
  rebuilt approach, a new name or a new build of the same feature keeps the count and never starts it again. Reads
  share a round only when the plan declares them together as one panel before any of them reports, each on work that
  does not change while the panel reads it. A reader added after findings, or a read of changed work, uses the next
  round. The builders' own checks, reruns of deterministic tests, QA and test runs that only run checks already
  defined, the research done before a build, and the replay of PWIZ-125 are not review rounds and keep their own
  scopes. Three is a ceiling, not a target: review stops as soon as its required reads pass, and no rule, stand-in or
  shortage of models adds a round. A stricter limit stays exactly as it is and stops review sooner, such as the
  bounded seal acceptance of PWIZ-028 or the bounds Plans/Decision_Policy.md gives the Auditor's requirements loop
  over the project pack.

  A feature is big when its journey under PWIZ-114 crosses more than one compiled unit of work, or when it crosses a
  contract that PWIZ-111 records as risky. Every other feature is small. A small feature's review starts with one
  lower-cost independent read: a single reader that built none of the work, chosen through the existing model
  selection of Checking finished work under MS-110 and run at its configured effort, never a panel. That read is the
  Auditor's first audit. When it is clean, the review stops there. When it shows a finding that matters, the builders
  repair it and a re-audit in the next round confirms the fix, within the three rounds. When a re-audit cannot show
  whether a fix holds, it answers not shown, and the rule for waiting units applies with the next re-audit in place of
  the final review. With no round left the feature is held as a failed last round. This adds no setting, changes no
  user override and sets no default.

  When the last round a feature may use leaves a finding that matters open, review is over for that feature: no read
  repeats and no reader is added. The Overseer leads the diagnosis from the evidence already captured, which is
  routing under MS-110 and not a review read, and records that evidence. It gives the work back to its author for one
  bounded repair: replacing the tangled layer at its owner, fixing a single shown defect, or retrying a sound
  implementation with a stated testable hypothesis and a measurable stop, and it records the repair and its stop. When
  the diagnosis does not show the cause, no repair is tried and the work stays held. The author reruns the
  deterministic checks and any replay PWIZ-125 requires, but no reader reads that repair, and the fix and its checks
  never sign the feature off. The feature keeps its findings, evidence, status, unresolved blockers and required
  approvals and is reported blocked under PWIZ-128 with its open findings, the Overseer's evidence, any repair made
  after the last round with its check results, and the missing verdict. It is never reported done or passed by
  default. Only a reviewer's pass is limited this way: the user's own decision to accept the feature with findings
  open ends the review, and the feature's summary records that decision in the user's words and lists each open
  finding.

  For a big feature, the plan records the order of its review by roles, never by model.

  A finding matters when it shows a wrong result, a crash, lost work, a security hole, a decision of the user's
  broken, the feature unfinished, or the feature or its look made worse. Only a finding that is shown under PWIZ-126
  and matters can start a fix, call for a confirmation or hold the feature. A fault older than the commit the work
  started from, that no acceptance item and no journey needs, is listed once under PWIZ-126 and never matters here; a
  failed acceptance item or journey matters whatever its cause.

  Round one is the review each unit of work gets while it is built. The plan declares those reads as one panel before
  the build starts, with a reader for each unit that built none of it, so they share one round. Each reads its own
  unit. No other pass of that kind runs over the finished feature. A fix that one of them asks for is confirmed in
  round two.

  Round two runs on the finished feature, on the build that joins its units, after the independent replay of PWIZ-125
  where the feature has a journey that needs one. The plan declares its reads as one panel. The wide reader reads the
  whole feature once, starting from the journey's result where there is one, and hunts for faults. It returns findings
  and gives no verdict. Beside it, the better-way reader reads the feature once for better ways to build it. It gives
  no verdict, never blocks and never calls for a confirmation. A suggestion that is taken becomes work of its own, and
  a big one reaches the user as a choice before the fixes and the final review. Where an acceptance item claims speed
  or memory, the better-way reader also looks for speed and memory gains there and gives each one as numbers measured
  before and after on the same workload and the same computer. A speed or memory number that an acceptance item states
  is held by that item's own check, not by this read. When a fix from round one waits for confirmation, the confirmer
  sits in the same panel. The plan declares that seat before the build, so the confirmer may answer for a fixed unit as
  soon as that unit's accepted checks pass, and the units that wait for it are built on a confirmed fix. It answers once
  for each fix, on that unit as it then stands, and its answers count in round two. Neither the wide read nor the
  better-way read ever runs again.

  A unit that waits for the repaired one starts once the confirmer has answered fixed. When it answers not fixed while
  the feature is still being built, the next fix is confirmed the same way by round three's confirmer, whose seat the
  plan declares before the build too, and that answer counts in round three. Such an early answer runs no part out of
  order. When the answer is not shown, a waiting unit starts if the final review that settles the finding
  cannot come before that unit is built. That is so for a unit of the same feature, and for one that this feature
  waits for. Any other unit waits for that review, or for a small feature's next re-audit. When round three's confirmer also answers
  not fixed, the feature is held as a failed last round.

  The confirmer is given only the findings whose fixes are due and the fixes made for them. For each finding it
  answers fixed or not fixed with PWIZ-126 evidence, or marks it not shown, and it raises nothing else; anything else
  it hands in is listed and starts no fix. Only a finding marked fixed with evidence closes. A finding marked not
  shown closes nothing and starts no fix, and the final review settles it. A finding from round two that is shown and
  matters, and a finding answered not fixed, become fixes before round three. The model that did the wide read never
  makes a fix for one of its findings.

  Round three is the final review and gives the verdict. The plan declares its panel together on the fixed build. The
  two verdict reviewers, two different models, each read the whole feature, including every fix made since round two,
  and each gives a verdict. They also settle any finding the confirmer marked not shown. When a finding of the wide
  read that is shown and matters, or a finding answered not fixed, waits for confirmation, the confirmer sits in the
  same panel and answers for it as in round two. The feature passes when neither verdict reviewer leaves a finding
  that matters open and every finding due for confirmation is closed as fixed with evidence.

  Small findings never block. Findings about style, naming or structure and unproven what-ifs are listed once under
  PWIZ-126. What an earlier reader of the feature listed as not blocking is handed to later readers as already listed,
  and they do not raise it again. A repeat starts no fix and no round.

  When rounds one and two fail on one kind of mistake, the premise is questioned under PWIZ-132 before round three is
  spent, so the last round reads what that question decided. The question belongs to the repair brief; it is not a
  review read and adds no round.

  Round three is the last. No round starts after it: no fresh start of the final review, no repeat of any read, no
  review of a redesign and no reader added after its findings. If every finding still open needs made-up or impossible
  input, the feature passes and each finding is recorded with its reason. If a finding that matters is still open,
  every finding stays recorded and the feature is held as a failed last round, as set out above.

  A feature that crosses a risky contract under PWIZ-111 waits for the user's yes to the final review's result only
  where the user has turned on an approval of Plans/human-in-the-loop.md that covers it, and it waits at that
  approval's decision point. Approvals stay off by default, as Plans/human-in-the-loop.md#HITL-014 says. Whenever no
  approval covers that result, even if other approvals are on, the feature finishes without the user's yes. Its
  summary says in plain words that the feature touched something risky and why it finished without that yes. For
  example, "This feature touched something risky. It was finished without your yes because no approval was set for
  this step." No part of this order depends on a person deciding mid-run, as Plans/Decision_Policy.md section 4
  requires.

  No model gives a verdict on its own work. In the final review, every unit of the feature, fixes included, is read by
  at least one verdict reviewer that built none of it. Nobody confirms a fix it built. The model chosen as wide reader
  never confirms or gives a verdict, even as a stand-in. A stand-in that did the wide read in its place may still
  confirm under the other rules. No model holds two seats of a pair: the two verdict reviewers, or the confirmer and a
  verdict reviewer in the same round. Each role has a stand-in that takes its seat when the role's model is
  unavailable or barred by these rules, as when the user picks one model for both verdict reviewers. When the user's
  models are too few for these rules, as with a single model, fresh sessions of the available models take the seats
  and the feature's summary says which rule could not be met. No role requires any particular model.

  The plan names the roles, the wide reader, the better-way reader, the confirmer and the two verdict reviewers, and a
  stand-in for each, never a model. In the one Default models list of Plans/Settings_System.md#SSYS-077, the user
  opens the advanced Review roles list under Checking finished work. It starts collapsed. The user can choose a
  different model for each role and each stand-in. Each override starts blank and shows the model and depth it
  inherits from Checking finished work. If that job is blank too, it follows Everyday model under MS-109. Clearing an
  override restores inheritance. The same stand-in and independence rules apply to chosen and inherited models. No
  reader reviews its own work.

  Plans/Settings_System.md owns how the list offers these choices. The Planning Wizard asks no question about them
  under PWIZ-115. Plans/Models_System.md owns how each role resolves to a model under the Auditor Model of MS-110 and
  owns the Auditor's audit-to-repair loop that runs this order. A role left with no usable model leaves the work
  blocked as MS-109 says, never passed. The gates for user projects in Plans/Progression_Gates.md own the check that
  each part ran in order. The plan's verification section records this order with Stage 4 of PWIZ-123. The Planning
  Wizard's own audits of plan text keep the bounded review of PWIZ-028.
gui_related: true
gui_classification_reason: The plan and feature summary name the roles. Settings shows their overrides and inherited models under Checking finished work.
depends_on: [DL-2616, PWIZ-111, PWIZ-114, PWIZ-115, PWIZ-123, PWIZ-125, PWIZ-126, PWIZ-128, HITL-014]
unblocks: []
acceptance_criteria:
  - "For each feature whose journey crosses more than one compiled unit or that crosses a risky contract under PWIZ-111, the plan records at most three review rounds: round one, the units' own reads declared before the build as one panel; round two, after any PWIZ-125 replay the feature needs, the wide reader's single read with the better-way reader once beside it and the confirmer for any fix from round one, which may answer for a fixed unit as soon as that unit's accepted checks pass; and round three, the final review by two verdict reviewers that gives the verdict, with the confirmer for any fix still due for confirmation."
  - "A small feature's review starts with one lower-cost independent read through the existing selection of Checking finished work at its configured effort, never a panel, and stops at once when that read is clean. Its reads, Auditor re-audits included, stop at three review rounds in all under this unit, and running out of rounds never certifies the feature. No setting, user override or default is added."
  - "PWIZ-129 is the one owner of the review limits of every feature. MS-110 and F3-396 refer to it and state no limit of their own."
  - "When the last round a feature may use fails, no reader is added. The Overseer diagnoses from the captured evidence and records it; the author makes one bounded repair, the tangled layer replaced at its owner, a single shown defect fixed, or a sound retry with a testable hypothesis and a measurable stop, that only deterministic checks follow; a cause that is not shown stays held, reported blocked under PWIZ-128."
  - "A judgment of the work's merits counts as a review read even when it is called QA or a test. Deterministic reruns, QA and test runs of defined checks and pre-build research keep their own scopes. PWIZ-028 and the requirements loop of Plans/Decision_Policy.md keep their stricter bounds unchanged."
  - "The verification section records the order with Stage 4 of PWIZ-123. The gate refuses a review that misses a required part, runs the parts out of order or runs a review round after the third."
  - "Every read that judges the feature counts toward the three rounds, including the units' reads, the wide read, the better-way read and every confirmation. Reads share a round only when the plan declared them together as one panel before any of them reported; a reader added after findings, or a read of changed work, uses the next round. The builders' checks, deterministic reruns and the PWIZ-125 replay use no round."
  - "A fix, a successor plan version, a rebuilt approach, a new name or a new build of the same feature keeps the feature's round count. No stand-in, fresh session or shortage of models adds a round."
  - "An accepted suggestion from the better-way reader becomes work of its own. A big suggestion reaches the user as a choice before the fixes and the final review. For an item that claims speed or memory, the reader looks for gains and gives before and after numbers for each gain on the same workload and computer. The item's own check still holds its target."
  - "The confirmer answers only on the findings whose fixes are due and their fixes, with fixed, not fixed or not shown, in the round after the fix: round two for fixes from round one, round three for fixes from round two. No read repeats."
  - "A unit whose fix from round one passes its accepted checks is confirmed before a unit that waits for it starts, and that answer counts in round two: the feature still has at most three rounds, and no fix is confirmed twice. Wrong: three pages are built on the repaired address check, and the confirmer then finds that it still lets a wrong address through."
  - "The confirmer cannot show either way whether the fix of the address check holds. A page of the same feature that waits for it starts, and the final review settles the finding. The sign-up of another feature waits for that review, unless a later unit of this feature needs the sign-up: then it starts too. Wrong: the page waits for the final review, and the final review waits for the page."
  - "The re-audit of a small feature in round two cannot show whether the fix holds: it answers not shown, a unit that waits starts as that rule says, and the re-audit of round three settles the finding. Wrong: the feature is done because nobody said not fixed, or the waiting unit has no answer."
  - "The re-audit of a small feature in round three answers not shown: the feature is held as a failed last round. Wrong: a fourth read, or a pass."
  - "The model that did the wide read makes none of the fixes for its findings. The confirmer must show PWIZ-126 evidence for both fixed and not fixed. Fixed closes the finding, not fixed sends it back for a fix, and not shown closes nothing and starts no fix."
  - "In round three both verdict reviewers read the whole feature, including every fix made since round two, and settle every finding the confirmer marked not shown. The feature passes when neither has an open finding that matters and every finding due for confirmation is closed as fixed with evidence."
  - "The plan names the wide reader, the better-way reader, the confirmer, the two verdict reviewers and a stand-in for each, and names no model; the models come from the one Default models list of SSYS-077, a blank role uses the model of the Checking finished work job of MS-109, which follows MS-109's own rule when it is blank too, and the wizard asks the user nothing about them. No role requires any particular model."
  - "Only a finding with PWIZ-126 evidence that shows a wrong result, a crash, lost work, a security hole, a decision of the user's broken, the feature unfinished, or the feature or its look made worse starts a fix; findings about style, naming or structure, unproven what-ifs, an old fault that no acceptance item and no journey needs, which PWIZ-126 lists once, findings already listed as not blocking and the better-way reader's suggestions never block or start a round, while a failed acceptance item or journey stays open whatever its cause."
  - "No model gives a verdict on work it built or confirms a fix it built, the model chosen as wide reader never takes the confirmer's seat, no model holds both seats of a pair, and too few models leave fresh sessions in the seats with the summary naming the unmet rule."
  - "If the user chooses the primary wide reader for the confirmer's seat or either verdict seat, an eligible stand-in takes that seat when available. The primary wide reader cannot take those seats as a substitute or give a verdict even when the wide read found nothing. A different model that stood in for the wide read may still confirm if otherwise eligible."
  - "When rounds one and two fail on one kind of mistake, the premise question of PWIZ-132 is answered in the repair brief before round three is dispatched, and it adds no round."
  - "At the end of round three, findings that need made-up or impossible input alone let the feature pass with their reasons recorded. If the user accepts the feature with findings open, the review ends and the summary records the decision in the user's words and lists each open finding."
  - "When the units' reads, the wide read and the final review each find a real fault, rounds one, two and three are the only rounds: no fourth read, no fresh start of the final review and no read of a later fix runs. A real finding still open after round three stays recorded; its author may fix it and rerun the deterministic checks and any PWIZ-125 replay, and the feature is reported blocked under PWIZ-128 with its open findings and its missing verdict, never done, unless the user accepts it with findings open."
  - "With approvals off by default or only an unrelated approval on, a risky feature finishes without waiting and its summary says in plain words that it touched something risky and finished without the user's yes. With an unrelated approval on it explains that no approval was set for this step. With a covering approval on, the feature waits for the user's yes to the final review's result at that approval's decision point under Plans/human-in-the-loop.md."
  - "Open Review roles under Checking finished work, choose distinct models for all five roles and their five stand-ins and reload. Each choice survives. Clear any override and it again shows the model and depth inherited from Checking finished work, following Everyday model under MS-109 when both are blank. The seven main settings stay seven."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: review_quality_drift
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Models_System.md, Plans/Settings_System.md, Plans/Progression_Gates.md, Plans/human-in-the-loop.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2616
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.15, section 2 bullets \"The review order for big work\" and \"Less Astra, and one review rule everywhere\" (card WF21), section 4 (level two for Feature and Risky work) and section 4b, rule 5 (what matters); SHA-256 5362255a2f11dc76bdfda0389961051cb5f3acc50550aa42464e8fb4a89bd161"
  - "/mnt/Cursor/agent-reports/v1/writers/vm.t3-97774136/cards/vm.t3-97774136--WIZ-REVIEW-ORDER.json (Jared answered option A); SHA-256 35abd4e183e8ba6436a5e073bb05fd3ff44954236e0b34adedf85bc7742db792"
  - "pm-mail 1209172123-a802 (opus-typed-decisions, 2026-12-09): option B for the yes that ends risky work, decided under Plans/Decision_Policy.md section 2"
  - "pm-mail 1216162505-d713 (codex-worknode-synthesis, 2026-12-16): Jared directed three review rounds total across all versions and fixes of the same work"
  - "pm-mail 1219195932-2ef1 (codex-worknode-synthesis, 2026-12-19): Jared's words dropping the Sol review requirement, 19:58Z"
  - "/mnt/Cursor/Agent-Guides/review-rounds.md, the shared rule for the limit of 2026-12-16 and the removal of 2026-12-19; SHA-256 59c07ecd4463424a8a10eac4421d0e7f269917a118e7dad453dc02e6c585845e"
  - "pm-mail 1219231201-67fb (codex-worknode-synthesis, 2026-12-19, D863): users' plans follow the three-round limit and the fresh start of the final review is withdrawn"
  - "pm-mail 1220063031-091c (codex-worknode-synthesis, 2026-12-20, D1070): every feature of a user's build shares the ceiling under one owner; small work starts with one lower-cost independent read; a failed final goes to diagnosis, never an extra reader"
  - "T3 message from codex-worknode-synthesis (2026-12-20, D1071): the Overseer leads that diagnosis and records the evidence, the repair and a measurable stop; the first read uses existing selection and configured effort; heading Review limits and the order of a feature review"
  - 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card plan-rules (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--plan-rules.json), rule 4: a repair is confirmed before anyone builds on it.'
preserved_exact_tokens:
  - "wide reader"
  - "better-way reader"
  - "confirmer"
  - "verdict reviewers"
negative_constraints:
  - Do not name a model in the plan's review order, require any particular model for a role, or ask the user which model reviews.
  - Do not start the final review over, run a fourth review round, or reset the round count for a fix, a new version, a new name or a rebuild.
  - Do not leave the wide read, the better-way read or any confirmation out of the three-round count, and do not repeat any of them.
  - Do not let fixes made after round three, or their deterministic checks, sign the feature off.
  - Do not give the confirmer's seat to the model chosen as wide reader or to a model that built one of the fixes it confirms.
  - Do not assign the model chosen as wide reader to the confirmer's seat or either verdict seat, even as a stand-in.
  - Do not let a finding already listed as not blocking, or a suggestion of the better-way reader, block a later round.
  - Do not make a risky feature wait for a person while the user's approvals are off.
  - Do not add a reader, a read or a round after the last round a feature may use, even to diagnose a failure.
  - Do not add a model setting, change a user override or set a default for the first read of a small feature.
  - Do not treat a judgment of the work's merits as QA or a test to keep it out of the count.
owner_hints: [Plans/Planning_Wizard.md, Plans/Models_System.md, Plans/Settings_System.md, Plans/Progression_Gates.md, Plans/human-in-the-loop.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2616, ContractName:Plans/Planning_Wizard.md#PWIZ-111, ContractName:Plans/Planning_Wizard.md#PWIZ-114, ContractName:Plans/Planning_Wizard.md#PWIZ-125, ContractName:Plans/Planning_Wizard.md#PWIZ-126, ContractName:Plans/Planning_Wizard.md#PWIZ-128, ContractName:Plans/Settings_System.md#SSYS-077, ContractName:Plans/Models_System.md#MS-109, ContractName:Plans/Models_System.md#MS-110, ContractName:Plans/human-in-the-loop.md#HITL-014, PolicyRule:Decision_Policy.md§4

## Later build practices addendum (DL-2623, 2026-12-09)

After the build practices of 2026-12-02, Jared adopted three more for his agent process: reuse of code forced by two checks, nothing asked for dropped without his own words, and questioning the premise after two failed rounds on one kind of mistake. On 2026-12-09 he chose that the plans the Planning Wizard writes for users carry all three. Plans/Decision_Log.md#DL-2623 records his words. These units add them to the build practices of DL-2615 by roles, and change no earlier unit.

### PWIZ-130 - Reuse Held By Two Checks: The Must-Call List And No Second Copy

```yaml
plan_unit_id: PWIZ-130
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The plan makes the build reuse code through two checks that a tool runs, never through advice. Both hold for every
  size of work in every project the plan covers. The Planning Wizard asks the user nothing and sets nothing for them.

  The first check is the must-call list. Each unit of work lists the existing code its new code must call, each entry
  as a name and the file it comes from, or says that it calls nothing. Before writing a unit, the planning run looks
  in the project for code that already does part of the work. It lists every piece the unit's new code must call
  and only those pieces. When a later unit of a feature needs a piece that an earlier unit of the same feature
  builds, the earlier unit names the piece and its file, and the later unit lists it, also when one builder makes both
  units. PWIZ-156 says which file such a piece gets. A unit without the list is incomplete and goes back to the planning run before the plan freezes.

  For each entry the gate must show that the code the change adds calls the named implementation from the listed
  file on the path that does the work. A direct call or an indirect call the gate can verify counts. The name must
  resolve to a real identifier in that file. Text in a string, a reference without a call or a call only on an
  unrelated path fails the check. A call is on the path that does the work when its line runs during one of the unit's
  accepted checks. Where the project keeps no record of the lines that ran, the gate lists the entry as not shown, and
  the session that accepts checks settles it from the lines of the change.

  After the plan freezes, a unit's list changes only with the yes of the session that accepts checks under PWIZ-124,
  recorded with the unit, never by the builder. A builder that finds a listed piece it does not make itself missing or
  unfit stops and records why. That session says yes only when the builder shows that the piece is not there under that
  name, or that it cannot do what the unit needs without a change the unit does not allow. More work is no reason. On a
  refusal the list stays and the change calls the listed piece. An approved change to the list goes into a successor
  version of the ApprovedPlanPack under PNC-015. The frozen original under PWIZ-010 stays unchanged.

  A change that names or calls a listed piece only for show and does that piece's job with code of its own breaks
  the unit's list. A reviewer shows it by the lines of the change, and it is a finding that matters.

  The second check finds a second copy. At the gate it runs on every change against the newest version of the
  project's main line. For a project outside Git it uses the fixed identity of the latest source and build under
  PWIZ-128. It fails a change that adds a near-copy of code already there or of other code in the same change.
  Copies already in the tree never fail it. It reports both places of each copy with a mark that stays the
  same when lines move, and the fix gets that report. What counts as a near-copy is set in the project's own settings
  for the check, found by running it on the project's real tree; the plan sets no values. A project that has no tree yet
  starts with the setting the check ships with and gets its own on the first joined build. Markup is not compared and is
  listed as not checked. Those settings are
  protected: a builder change that edits them fails the gate. A file in a language the check cannot read is listed as
  not checked; it neither fails the change nor counts as clean.

  A copy that has to stay goes the way of a silencing switch under PWIZ-119. The builder keeps it and names its mark
  and why calling the existing piece is wrong at that place. The session that accepts checks says yes only when the
  existing piece cannot be called by a legal way, such as across a wall of PWIZ-118, or when the two pieces only look
  alike and must stay free to change apart. A copy that was only quicker to write is refused, and the code then calls
  the existing piece. The gate stays failed for each mark, even a disputed one, until that yes is recorded with the
  unit and the mark or a rerun after a correction no longer flags it. The builder never accepts a copy alone. A
  plan may say that a copy is expected and why, but that admits nothing.

  A copy that the check passed never blocks a review: a reviewer that sees one lists it once with both places under
  PWIZ-126. A fault of the check itself, such as calling something a copy that is not one, is recorded for its
  settings. Recording the fault adds no separate hold and cannot clear a failed gate. Copies already in an existing
  project stay, and the plan orders no cleanup of them unless the user asks. The cleanup pass of PWIZ-127 covers
  only the duplicate patterns the work created. The gates for user projects in Plans/Progression_Gates.md own both
  checks, the copy check's settings and the record of accepted copies.
gui_related: false
gui_classification_reason: Both checks run at the gate on the user's project; no screen changes, and the plan review shows each unit's list with the unit's other bounds.
depends_on: [DL-2623, PWIZ-010, PWIZ-118, PWIZ-119, PWIZ-124, PWIZ-126, PWIZ-127, PWIZ-128, PNC-015]
unblocks: []
acceptance_criteria:
  - "Each unit of work lists the existing code its new code must call, as a name and a file, or says it calls nothing, and a unit without the list goes back to the planning run before freeze."
  - "Before writing a unit, the planning run finds a known helper the new code must call and lists its name and file. When an earlier unit builds a helper a later unit needs, the earlier unit names it and its file and the later unit lists both. In both cases a list that says the caller needs nothing fails."
  - "Importing the listed formatter and keeping it in a registry while the export calls a different formatter fails the gate. A string, a call to the same name from another file or a call only outside the export path also fails. A direct or verified indirect call to the listed implementation on the export path passes the must-call check."
  - "A reviewer who shows from the changed lines that the code calls the helper only for show and does the work itself has shown a finding that matters."
  - "After freeze the builder stops and records why a listed piece it does not make itself is missing or unfit. Only the session that accepts checks may approve a change, with proof that the name is missing or that using the piece requires a change the unit forbids. Its yes is recorded with the unit and the new list goes into a successor ApprovedPlanPack, leaving the original intact. Extra work alone gets a refusal and the gate still requires the original call."
  - "The gate fails a change that adds a near-copy of existing code, even when the original reached the main line after planning, or of other code in the same change. The same comparison outside Git uses PWIZ-128's fixed identity for the latest source and build. Copies already in the tree never fail the change."
  - "The fix receives both locations of each copy and its mark. Moving the lines changes the locations but leaves the mark unchanged. A file in an unsupported language is listed as not checked and neither fails the change nor counts as clean."
  - "A copy that has to stay passes only with the yes of the session that accepts checks recorded with its mark, never on the builder's word, and a copy that was only quicker to write is refused."
  - "That session may accept a mark only when there is no legal way to call the existing piece or when the pieces only look alike and must be free to change apart. A wall with a legal way to make the call does not by itself justify a copy."
  - "A disputed mark still fails the gate after a checker fault is logged. That same mark stops blocking only with independent approval recorded against the unit and mark or when a corrected rerun clears it. The logged fault adds no hold of its own."
  - "A copy the check passed never blocks a review, and the plan orders no cleanup of old copies unless the user asks."
  - "The copy check's settings are protected: a builder change that edits them fails the gate."
  - "The Planning Wizard asks no question and sets no setting for either reuse check."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: review_quality_drift
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2623
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.15, SHA-256 5362255a2f11dc76bdfda0389961051cb5f3acc50550aa42464e8fb4a89bd161, section 2 bullet \"Reuse is forced by two checks, both before the live run\" (card WF22) and section 4e"
  - "Second reading of the plan stack, 2026-12-23, point 5 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/panel-2/RULINGS-programs.md)"
preserved_exact_tokens:
  - "must-call list"
  - "near-copy"
negative_constraints:
  - Do not let a builder change a unit's must-call list or accept a copy on its own.
  - Do not fail a change for copies that were already in the tree.
  - Do not set the copy check's thresholds in the plan.
owner_hints: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2623, ContractName:Plans/Planning_Wizard.md#PWIZ-010, ContractName:Plans/Planning_Wizard.md#PWIZ-118, ContractName:Plans/Planning_Wizard.md#PWIZ-119, ContractName:Plans/Planning_Wizard.md#PWIZ-124, ContractName:Plans/Planning_Wizard.md#PWIZ-126, ContractName:Plans/Planning_Wizard.md#PWIZ-127, ContractName:Plans/Planning_Wizard.md#PWIZ-128, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-015

### PWIZ-131 - Nothing Asked For Is Dropped Without The User's Own Words

```yaml
plan_unit_id: PWIZ-131
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  No fix, review finding, recovery, plan change or recommendation removes, weakens, narrows or postpones a feature or
  an acceptance item that the user asked for or the approved plan holds, unless the user approves that exact cut in
  their own words. The record of the cut quotes those words and says where the user gave them, such as an answer to a
  decision or a Planning Amendment the user accepted. No agent decides a cut: not the builder, a reviewer, whoever
  judges findings, the Auditor or the planning run. The Planning Wizard asks the user nothing and sets nothing for
  this rule.

  An item that cannot be delivered as asked stays open. The feature's summary says exactly what blocks it and proposes
  ways to deliver it, and the question reaches the user as a plain decision; until the user answers, the item stays
  open and the feature is not done. An item moves to a later unit of work only when the plan names that unit and the
  unit carries the item with its check, so the item is still checked. Moving an item out of the feature is a cut. An
  item that stops real use blocks the feature until it works or the user cuts it in their own words.

  Ending a failed trial under PWIZ-115, removing duplicate code, or retiring what the plan itself retires is not a
  cut. A cut the user approved counts as skipped under PWIZ-128, and the feature's summary lists it with the user's
  words. The gates for user projects in Plans/Progression_Gates.md own the check that a feature reported done has
  every item shown working under PWIZ-128 or cut in the user's own words. Accepting a review with findings open
  approves no cut by itself. An approved verification exception keeps its separate outcome under PWIZ-128.
gui_related: false
gui_classification_reason: A cut reaches the user only as a plain decision and in the feature's summary, both existing surfaces.
depends_on: [DL-2623, PWIZ-115, PWIZ-128]
unblocks: []
acceptance_criteria:
  - "A feature or acceptance item is removed, weakened, narrowed or postponed only with the user's approval of that exact cut in their own words, and the record quotes the words and where they were given."
  - "No builder, reviewer, judge, Auditor or planning run decides a cut."
  - "An item that cannot be delivered stays open with what blocks it and proposed ways to deliver it, moves to a later unit only when that unit is named and carries the item with its check, and moving it out of the feature counts as a cut."
  - "The user gets a plain decision about the undeliverable item. Until the user answers, the item stays open and the feature cannot be reported done."
  - "The gate refuses to report the feature done if even one item is neither shown working nor expressly cut by the user. This holds when its check ran and failed and even when the user accepted the review with findings open."
  - "A cut the user approved counts as skipped and is listed in the feature's summary with the user's words."
  - "An approved verification exception alone cannot complete the work. When PWIZ-128's conditions are met, the work is reported as completed_with_approved_verification_exception, the check keeps its outcome and the item is neither shown working nor counted as a cut."
  - "The Planning Wizard asks no question and sets no setting to apply this rule. The user still decides what to do about an item that cannot be delivered."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: owner_decision_fidelity
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2623
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.15, SHA-256 5362255a2f11dc76bdfda0389961051cb5f3acc50550aa42464e8fb4a89bd161, section 2 bullet \"Nothing asked for is dropped without his approval in his own words\" (card NODROP-1) and section 4b, rule 7"
preserved_exact_tokens:
  - "own words"
negative_constraints:
  - Do not treat an agent's recommendation, a review finding or a recovery step as approval to drop or weaken what was asked for.
  - Do not move an item to a later unit that the plan does not name or that does not carry the item's check.
owner_hints: [Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2623, ContractName:Plans/Planning_Wizard.md#PWIZ-115, ContractName:Plans/Planning_Wizard.md#PWIZ-128

### PWIZ-132 - After Two Failed Rounds On One Kind Of Mistake, The Next Round Questions The Premise

```yaml
plan_unit_id: PWIZ-132
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The plan carries this rule for every repair loop of the build: a unit's own review rounds, the review rounds of
  PWIZ-129, the acceptance of checks under PWIZ-124 and the Auditor's audit-to-repair loop. After two failed rounds on
  one kind of mistake, the next round attacks the premise: before anyone tries the same kind of fix again, it asks
  whether the unit of work, the check, or the approach is wrong. Where a limit leaves only one more review round, as
  when rounds one and two of PWIZ-129 fail on one kind of mistake, the question is answered before that last round is
  spent, so the last round reads what it decided. The Planning Wizard asks the user nothing and sets nothing for this
  rule.

  The brief for that round says that two rounds failed on that kind of mistake and carries the question. Its answer
  goes the way the plan already sets: a wrong unit of work changes through a successor version of the plan, a wrong
  check goes back through acceptance under PWIZ-124, and a wrong approach is rebuilt from one combined brief.
  Questioning the premise never cuts what was asked for, since a cut still needs the user's own words under PWIZ-131.
  It is the author's work in the repair brief, not a review read, and it adds no round to any limit: a successor
  version, a check sent back or a rebuilt approach keeps the round count it had.

  Plans/Executor_Protocol.md owns recognising that two failed rounds share one kind of mistake, through the repeated
  failure signatures it owns under PWIZ-127. Once the right fix is known, PWIZ-127 still moves a repeated mistake to a
  stronger guard.
gui_related: false
gui_classification_reason: It changes the brief of a repair round only; no screen changes.
depends_on: [DL-2623, PWIZ-124, PWIZ-127, PWIZ-129, PWIZ-131]
unblocks: []
acceptance_criteria:
  - "After two failed rounds on one kind of mistake in any repair loop of the build, the next round's brief says so and asks whether the unit of work, the check or the approach is wrong before the same kind of fix is tried again."
  - "Its answer changes the unit through a successor plan version, sends the check back through acceptance, or rebuilds the approach from one combined brief, and it adds no round and cuts nothing."
  - "Where the next review round is the last one a limit allows, as round three of PWIZ-129, the premise is questioned and answered in the repair brief before that round is dispatched. A successor plan version, a check sent back or a rebuilt approach keeps the round count it had."
  - "The Planning Wizard asks no question and sets no setting for this rule."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: review_quality_drift
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Executor_Protocol.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2623
  - "/mnt/Cursor/share/t3-code/2026-11-27-agent-process/PLAN.md v3.15, SHA-256 5362255a2f11dc76bdfda0389961051cb5f3acc50550aa42464e8fb4a89bd161, section 2 bullet \"The six picks\" and section 4b, rule 5"
preserved_exact_tokens:
  - "attacks the premise"
negative_constraints:
  - Do not try the same kind of fix a third time before the premise has been questioned.
  - Do not use questioning the premise to drop or weaken what was asked for.
  - Do not spend the last review round a limit allows before the premise has been questioned.
owner_hints: [Plans/Planning_Wizard.md, Plans/Executor_Protocol.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2623, ContractName:Plans/Planning_Wizard.md#PWIZ-124, ContractName:Plans/Planning_Wizard.md#PWIZ-127, ContractName:Plans/Planning_Wizard.md#PWIZ-129, ContractName:Plans/Planning_Wizard.md#PWIZ-131

## Typed decision cards owner addendum (Jared's CARDS-1 answer, 2026-12-07)

On 2026-12-07 Jared answered card CARDS-1 with option A: decision cards work like the cards he answers in AI Account Center. Plans/Decision_Log.md#DL-2624 records that answer and the parts of the 2026-09-09 rule (DL-036) it changes. PWIZ-133 owns the shape of a typed decision card, its panel, how the owner answers it and what each answer records. DL-036's artifact, its one card answered at a time, its four response types, Ask a question and its rule that nothing is answered automatically stay. Scout's cards (Plans/Scout_Competitive_Analysis.md) are typed decision cards. These owners keep their mechanics and take the matching change in the same landing: the decision record (Plans/Decision_Log.md), the decision artifact and the questionnaire mechanism (Plans/assistant-chat-design.md), the typed envelope (Plans/Contracts_V0.md#CV-328), disposition storage (Plans/storage-plan.md#SP-258), research packets (Plans/External_Research.md), the shared question counter (Plans/Assistant_Plan_Runtime.md), commands and wiring (Plans/UI_Command_Catalog.md, Plans/UI_Wiring_Rules.md, Plans/Wiring_Matrix.md, Plans/Commands_System.md), visual presentation (Plans/FinalGUISpec.md), how WorkNode creation reads the records (Plans/Plan_To_Node_Compilation.md#PNC-041) and the checks (Plans/Automated_Testing_System.md).

### PWIZ-133 - Typed Decision Cards

```yaml
plan_unit_id: PWIZ-133
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Every product choice the Planning Wizard brings to the owner is a typed decision card. That covers research and
  audit decisions under DL-036 and PWIZ-027, and Scout's cards (Plans/Scout_Competitive_Analysis.md). A card shows:
  a plain name; the question in one sentence; why it came up; two or more options, each with what you get and what
  it costs, exactly one of which keeps the plan as it is; the suggested answer, one of the options, with its reason,
  when the producing owner has one, because a missing suggestion is never invented; and an evidence block, such as
  how other products do it, with each item tied to its source. Evidence is never invented: when none is available,
  the card says so and keeps the provenance its producing owner requires, and an absent item never satisfies evidence
  that owner requires. Each card is hard or soft. It is hard when its options
  differ in data safety, security or whether it can be undone, as Plans/Scout_Competitive_Analysis.md#SCA-014 defines
  data_safety, security and cannot_undo, or when it puts a risky choice under PWIZ-012, such as one about money or
  personal data; every other card is soft. The producing owner sets which. Status stays in
  text labels, with no coloured bars, stripes or emoji, as DL-036 requires.

  Cards sit in their own decision cards panel tab, never in the chat transcript. The panel shows an overview of every
  waiting card and one detailed card at a time. The owner picks the detailed card from the overview, in any order,
  and answers it there; the overview itself answers nothing. The agent may switch the panel to a card and point at it,
  and never answers it. By default an answered card stays detailed with its new status; the agent may switch the panel
  while the owner has an unsent edit, which is kept with the card version it was written for; pointing at a card is a
  text label; and when an Ask a question reply arrives while another card is detailed, the panel stays where it is and
  the overview marks the card that has the reply. No response, selection or loss of focus happens silently. The full
  decision artifact stays openable, as DL-036 requires; it lists every card of its
  packet, and a card that was not asked appears there labelled not asked, as context only, with any reason its
  producing owner recorded for not asking it. On a reload or resume the
  panel reopens the card that was last detailed, as ordinary interface state, when that card is still waiting at the
  same version, and otherwise opens on the overview; navigation never answers a card.

  The owner answers a card only by an explicit action on the detailed card, with one of DL-036's four response types.
  Approve is choosing an option that changes the plan. Deny is choosing the option that keeps the plan as it is. Deny
  with changes is choosing None of these, something else and writing what the owner wants instead; the text is read
  back for the owner to confirm. With Ask a question, the question goes to research or the agent, the card stays
  pending, and the card is shown again with the answer. There is no fifth response type, no default answer and no
  multiple selection.

  Accept all suggested answers is one explicit action in the panel, separate from every card. It applies to exactly
  the waiting cards the overview listed when the owner chose it, each at the version listed. For each eligible card
  that has a suggested answer, it records that card's own answer through the same answer path, with the response type
  of the suggested option. A card with no suggested answer, a card that arrived or changed after the overview listed
  it, and a card that was not asked are left as they are, and so is a card whose Ask a question still waits for its
  reply, until the owner has the reply or answers the card explicitly, and so is a card with an unsent edit that
  differs from its suggestion. It approves no category, count or pattern: each record names its own card and option.
  It is one operation: the cards it may answer are fixed when the owner chooses it, and each answer it records gets
  its own durable acknowledgement. When a write is interrupted, a retry of that operation records only the cards not
  yet acknowledged that are still eligible; it never writes an acknowledged answer again and never applies a
  suggestion to a card that changed, and anything that alters the operation's inputs needs the owner's fresh choice.
  A completed operation returns its recorded result. For example, the owner accepts the suggestions of five listed
  cards, storage fails after two answers are acknowledged, and one of the other three changes before the retry: the
  retry records the two still waiting at their listed versions, leaves the changed card for the owner and names it
  in its result, and any later retry returns that same result. A card whose owner requires a stricter approval keeps
  it: Accept all suggested answers
  leaves such a card as it is, to be answered on its own card. A PWIZ-112 deferral list is one, approved only by a
  decision that names each exact unit and shows its proposed disposition and the list's SHA-256 before the positive
  action. Accept all suggested answers never answers a hard card: every hard card stays shown and waits until the
  owner answers it on its own card, so one click covers only soft cards with an explicit suggested answer (Jared's
  answer A to card ACCEPT-ALL-1, Plans/Decision_Log.md#DL-2624). Silence answers nothing.

  Silence never counts. Dismissal, closing the panel, switching cards, a timeout, an end of input, a reload, a resume
  or the end of a session answers nothing, and no agent answers a card on the owner's behalf.

  Which cards are asked is the producing owner's rule. For Scout, Plans/Scout_Competitive_Analysis.md#SCA-015 asks
  every hard card, except one the deck's preparation records before questions as already settled, with its exact
  binding source, and up to 10 soft cards per plan or plan part, counted apart from the hard cards and from the shared
  question counter (QMAX, Plans/Assistant_Plan_Runtime.md#QMAX-021). For an ordinary plan, before any card of a Scout
  deck is asked, the Wizard's deck preparation records one explicit primary owning unit for each card whose cited
  units fall in more than one plan part, never the first unit listed by default; a soft card whose home it cannot
  settle stays not asked, with that reason shown, and it records each card that SCA-015's one preparation rule treats
  as already settled, with its exact binding source (SCA-015). A card that was not asked is recorded as not
  asked. It is kept apart from a card that was asked and is still pending, it is never listed as waiting, and it is
  never applied as a change. It leaves the plan text it cites standing as the owner's stated intent, which that text
  is only where it states the intent explicitly and completely; its suggestion supplies no default, creates no answer
  and clears no blocker. Where the text leaves the owner's intent genuinely missing, that is a required clarification
  under Plans/Decision_Policy.md#DP-032 and sections 6.2 and 6.3 whether or not a card was asked, and it blocks
  Approve And Build and Start Run until it is resolved (PWIZ-012, PWIZ-038). PWIZ-010 carries each not-asked card
  into the ApprovedPlanPack, one recorded as already settled with its reason and its source and every other one as a
  context record, never as a disposition, a change or an unresolved item, and
  Plans/Plan_To_Node_Compilation.md#PNC-041 says how WorkNode creation reads it;
  Plans/Scout_Competitive_Analysis.md#SCA-020 applies this to Scout. At Approve And Build (PWIZ-010), a hard card
  that was asked and is still pending blocks approval, as material unresolved intent does under PWIZ-012. A soft card
  still pending does not block it: it is never applied, the plan text it cites stands, and it stays visible as
  pending, in the panel and in its record in the ApprovedPlanPack. Nothing approves a card automatically.

  Each answer is recorded with SP-258's existing dispositions. Approve records approved, with the chosen option. Deny
  records denied, with the option that keeps the plan. Deny with changes records denied_with_changes, with the owner's
  exact text. Ask a question leaves the card pending. The record also keeps the card's version, every option it
  offered, whether the answer was given on the card or through Accept all suggested answers, and when. Not asked is
  never written as a disposition.

  A card, its options, its suggested answer and its evidence approve nothing (Plans/External_Research.md#ERS-001).
  Only the owner's answer is a decision. It reaches the plan through the existing topic and amendment path (PWIZ-027)
  and the separate Approve And Build step (PWIZ-010). Every model call that drafts a card, its options, its suggested
  answer or its evidence is recorded under Plans/usage-feature.md#UF-090, with the run that asked for it.
gui_related: true
gui_classification_reason: Defines the user-visible decision card, its panel, its answers and the Accept all suggested answers action.
split_recommended: false
depends_on: [DL-2624, DL-036, ERS-001, UF-090, SCA-014, SCA-015, DP-032, PWIZ-012, PWIZ-112]
unblocks: [SCA-017, SCA-018, SCA-020, PWIZ-010, PWIZ-013, PWIZ-027, PNC-041, ACD-459, ACD-467, CV-328, SP-258, ERS-005, ERS-007, ERS-1510, ATS-054, UCC-161, UIW-022, WM-053, F3-550]
acceptance_criteria:
  - "Every typed decision card shows a plain name, a one-sentence question, why it came up, two or more options each with what you get and what it costs and exactly one keeping the plan as it is, the suggested answer with its reason when the producer has one and never an invented one, an evidence block whose items are tied to sources, and whether it is hard or soft under SCA-014's categories and PWIZ-012. Evidence is never invented: when none is available the card says so, and an absent item never satisfies evidence its producing owner requires."
  - "Cards appear only in their own panel tab, never in the chat transcript. The panel shows an overview of every waiting card and one detailed card at a time, which the owner picks in any order; the overview answers nothing; the agent can switch the panel to a card and point at it; the full artifact stays openable and lists every card, a not-asked card labelled not asked as context only, with any reason recorded for not asking it. A reload or resume reopens the last detailed card when it still waits at the same version, and otherwise the overview; navigation answers nothing. By default an answered card stays detailed with its status, an agent's switch keeps the owner's unsent edit with the card version it was written for, pointing is a text label, and an Ask a question reply that arrives while another card is detailed is marked in the overview without moving the panel; no response, selection or loss of focus happens silently."
  - "A card is answered only by an explicit owner action on the detailed card with one of the four response types: an option that changes the plan (approved), the option that keeps it (denied), None of these, something else with the owner's exact text read back (denied_with_changes), or Ask a question, which leaves the card pending until it is shown again with the answer."
  - "Accept all suggested answers is one explicit panel action. It applies only to the cards the overview listed, at their listed versions, records each eligible card's own answer from its suggested option, and leaves cards with no suggestion, new or changed cards and not-asked cards as they are, leaves a card whose Ask a question still waits for its reply until the owner has the reply or answers it explicitly, leaves a card with an unsent edit that differs from its suggestion, and leaves a card whose owner requires a stricter approval, such as a PWIZ-112 deferral list, for its own card. It never answers a hard card: every hard card stays shown and waits for the owner's answer on its own card."
  - "Accept all suggested answers is one operation: its eligible cards are fixed when the owner chooses it and each answer gets its own durable acknowledgement. After an interrupted write, a retry records only unacknowledged cards that are still eligible, never writes an acknowledged answer again or applies a suggestion to a changed card, and altered inputs need the owner's fresh choice; a completed operation returns its recorded result. In the five-card example, with two answers acknowledged before the failure and one card changed before the retry, the retry records two and names the changed card."
  - "Dismissal, closing the panel, switching cards, timeout, end of input, reload, resume and the end of a session answer no card and change no record. No agent answers a card for the owner."
  - "Not asked and asked-but-pending are separate states, in the record and on screen. A not-asked card is never listed as waiting and never applied as a change; PWIZ-010 carries it as a context record, or as already settled with its reason and its source, never as an unresolved item, and its suggestion supplies no default, creates no answer and clears no blocker."
  - "Genuinely missing intent in the text a card cites stays a required clarification under DP-032 that blocks Approve And Build and Start Run, whether or not the card was asked."
  - "At Approve And Build a hard card still pending blocks approval; a soft card still pending does not block it, is never applied, leaves the plan text it cites standing and stays visible as pending in the panel and in the ApprovedPlanPack; nothing approves a card automatically."
  - "For Scout, every hard card is asked, except one the deck's preparation records before questions as already settled with its exact binding source (SCA-015), and up to 10 soft cards per plan or plan part, counted apart from hard cards and from QMAX; for an ordinary plan the Wizard's deck preparation records each multi-part card's primary owning unit before questions, never by list order, a soft card it cannot place stays not asked with its reason, and it records settled cards under SCA-015's one preparation rule."
  - "Each answer is recorded in SP-258's existing disposition set, with the card version, every offered option, the chosen option or the exact text where given, how it was given and when. Not asked is never written as a disposition."
  - "No card content, suggested answer or evidence counts as a decision, and every model call that drafts a card is attributed under UF-090."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-new-contracts-verify.py
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - Runtime behaviour of the panel, Ask a question, Accept all suggested answers eligibility and silence; NOT_RUN until native handlers exist (Plans/Automated_Testing_System.md#ATS-054)
risk_class: decision_review_flow_drift
reasoning_tier: high
context_scope: typed_decision_cards
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/assistant-chat-design.md, Plans/Decision_Log.md, Plans/Contracts_V0.md, Plans/storage-plan.md, Plans/External_Research.md, Plans/FinalGUISpec.md, Plans/UI_Command_Catalog.md, Plans/UI_Wiring_Rules.md, Plans/Wiring_Matrix.md, Plans/Commands_System.md, Plans/Assistant_Plan_Runtime.md, Plans/Plan_To_Node_Compilation.md, Plans/Automated_Testing_System.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2624
  - Plans/Decision_Log.md#DL-036
  - "/mnt/Cursor/agent-reports/v1/writers/windows.opus-typed-decisions/cards/windows.opus-typed-decisions--CARDS-1.json, Jared's answer A of 2026-12-07; SHA-256 abf559ea64f776678c11e736d1b6e130d1bc2daf0a82718481d72fe2bbc0861c"
  - "/mnt/Cursor/agent-reports/v1/writers/windows.opus-typed-decisions/cards/windows.opus-typed-decisions--ACCEPT-ALL-1.json, withdrawn with Jared's answer A, relayed by synthesis on 2026-12-19; SHA-256 d205c1daa0355b7a07bf766f395765e1d2f6ad5a916623f357fcfa78c661a613"
  - Plans/Scout_Competitive_Analysis.md#SCA-015
preserved_exact_tokens:
  - "Silence never counts"
  - "Accept all suggested answers"
  - "None of these, something else"
  - "Ask a question"
  - "not asked"
  - "up to 10 soft cards"
negative_constraints:
  - Do not treat silence, dismissal, closing the panel, a timeout, a reload, a resume or the end of a session as an answer.
  - Do not let Accept all suggested answers answer a hard card.
  - Do not put typed decision cards in the chat transcript, and do not make the overview an answerable card.
  - Do not add a fifth response type, a default answer or multiple selection, and do not invent a suggested answer.
  - Do not merge not asked into pending, and do not write not asked as a disposition.
  - Do not let a not-asked card's suggestion supply a default, create an answer or clear a blocker.
  - Do not let Accept all suggested answers answer a card whose owner requires a stricter approval.
  - Do not let Approve And Build approve, apply or hide a card that is still pending.
  - Do not let an agent, a research finding or a suggested answer decide for the owner.
owner_hints: [Plans/Planning_Wizard.md, Plans/assistant-chat-design.md, Plans/Decision_Log.md, Plans/storage-plan.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2624, ContractName:Plans/Decision_Log.md#DL-036, ContractName:Plans/storage-plan.md#SP-258, ContractName:Plans/External_Research.md#ERS-001, ContractName:Plans/usage-feature.md#UF-090, ContractName:Plans/Scout_Competitive_Analysis.md#SCA-014, ContractName:Plans/Scout_Competitive_Analysis.md#SCA-015, ContractName:Plans/Decision_Policy.md#DP-032, ContractName:Plans/Planning_Wizard.md#PWIZ-012, ContractName:Plans/Planning_Wizard.md#PWIZ-112, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-041

### PWIZ-134 - The Plan Sets Up The Basic Checks First And Records Which Further Practices Apply

```yaml
plan_unit_id: PWIZ-134
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Plans/Automated_Testing_System.md#ATS-407 owns the seven basic checks. The planning run makes their setup the
  first unit of the plan, and every unit that adds a feature depends on it. For a new product PWIZ-118 gives a
  layout, that same unit also sets up the layout. A plan for a project whose checks are already set up records
  them and plans no second setup. A language the plan brings in gets its setup in the unit that brings it. Plan
  review names each check that is turned off, and each old fault stays listed as ATS-407 says.

  Plans/Automated_Testing_System.md#ATS-406 owns eight practices with their triggers, checks, times and switches. The
  planning run compares each requirement with those triggers and records every match beside the PWIZ-120 record of the
  same requirement: the practice, the fact that triggered it, its check, its time and its effective setting. Stage 5 of
  PWIZ-123 covers these records too. A requirement that matches nothing records nothing.

  The planning run compares again when a Planning Amendment or a successor plan adds a parser, saved data, a second
  writer, a background job, a network call, a hosted release or a language. New matches join the record before the
  affected unit is built.

  The planning run asks the user nothing about technique. It asks one plain question, and only when the project is
  already used by people other than the user, a change cannot be undone by putting the earlier version back, and the
  product can serve two versions at once: whether to release to everyone at once or to a small group first. The card
  says what each answer costs in time. The card is a hard typed decision card under PWIZ-133: without an answer Approve
  And Build waits.
gui_related: false
gui_classification_reason: The records appear in the existing Testing topic and plan review, and the one question uses the typed decision card of PWIZ-133.
depends_on: [DL-2640, PWIZ-004, PWIZ-118, PWIZ-120, PWIZ-122, PWIZ-123, PWIZ-133, ATS-406, ATS-407]
unblocks: []
acceptance_criteria:
  - "The first unit of a plan for a new project sets up the seven basic checks, and every feature unit depends on it. The next plan for the same project plans no second setup. When that plan adds a second language, the unit that brings it sets up the checks for it."
  - "A plan for a script with no trigger still sets up the basic checks, records none of the eight practices and asks no question about them."
  - "A plan that rewrites a price calculation behind an unchanged promise records the comparison of both versions with the requirement, the triggering fact, its check and its time."
  - "Adding a background job through a successor plan adds the matching record before the affected unit is built."
  - "A first release with no users brings no release question. A change to saved data of a hosted service that people already use, which cannot be undone, brings exactly one, in plain words with the time each answer costs."
  - "While that release question is unanswered, Approve And Build is refused and names this card. Once it is answered, with either answer, the same approval goes on."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2640
  - "/mnt/Cursor/share/t3-code/2026-12-15-quality-defaults/README.md, 'When checks activate'; SHA-256 71f54d2a51b36406f4cb59d5e800781c699b604aa7274125a9fa8889f6aa9f91"
preserved_exact_tokens:
  - "ATS-406"
  - "ATS-407"
negative_constraints:
  - Do not plan a feature unit that can start before the basic checks are set up.
  - Do not repeat ATS-406's triggers or times in a plan rule; record the match.
  - Do not ask the user which testing technique to use.
owner_hints: [Plans/Planning_Wizard.md, Plans/Automated_Testing_System.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2640, ContractName:Plans/Planning_Wizard.md#PWIZ-004, ContractName:Plans/Planning_Wizard.md#PWIZ-118, ContractName:Plans/Planning_Wizard.md#PWIZ-120, ContractName:Plans/Planning_Wizard.md#PWIZ-122, ContractName:Plans/Planning_Wizard.md#PWIZ-123, ContractName:Plans/Planning_Wizard.md#PWIZ-133, ContractName:Plans/Automated_Testing_System.md#ATS-406, ContractName:Plans/Automated_Testing_System.md#ATS-407

## Screen buttons addendum (2026-12-22)

### PWIZ-155 - Open The Planning Wizard Page

```yaml
plan_unit_id: PWIZ-155
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  Open Planning Wizard on Settings, Browser and PRD / Planning Wizard in the plans row of Orchestrator show
  the Planning Wizard page. Both use the local action ui.planning_wizard.open, which has no command, no
  handler and no event.
  Opening starts no run, changes no plan and asks no model. cmd.planning_wizard.start stays the only way to
  start a run.
  The page shows what is there: the plan in work, or its start page when there is none. A page that is already
  open is brought to the front.
  Back returns to the page and the place the person came from.
  Without an open project the button is greyed out and says: Open a project first. The page works offline, and
  what needs a connection says so there.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [PWIZ-020]
unblocks: []
acceptance_criteria:
  - "Pressing the button with no plan in work shows the start page, and the number of runs is as before. Wrong: a new run is there."
  - "A plan is in work: the page shows it where it stands. Wrong: it starts again at the first step."
  - "The page is already open: one page, in front. Wrong: two of them."
  - "No project is open: greyed out with the sentence. Wrong: a practice project is made."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: opening_a_page_starts_work
reasoning_tier: standard
context_scope: planning_wizard_open
implementation_surfaces:
  - Plans/Planning_Wizard.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 14"
  - "Concepts/PMConcept7.html, pm51-browser-wizard, ui.planning_wizard.open (concept page)"
preserved_exact_tokens:
  - "PWIZ-155"
  - "ui.planning_wizard.open"
  - "cmd.planning_wizard.start"
negative_constraints:
  - "Do not start a run from a button that opens the page."
owner_hints:
  - Plans/Planning_Wizard.md
```

ContractRef: ContractName:Plans/Planning_Wizard.md#PWIZ-020, ContractName:Plans/UI_Command_Catalog.md#UCC-252

## What waits for what in a build (2026-12-23)

### PWIZ-156 - Strands Side By Side And A File Of Its Own For Shared Code

In a rehearsal of December 23 eight pieces of work stood in one line, because each changed the same style sheet. Most of
them needed nothing from the one before. This unit says when one piece may wait for another, and where code goes that
two pieces need.

```yaml
plan_unit_id: PWIZ-156
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Wizard.md
canonical_text: >-
  The plan says which unit of work waits for which, and whether it waits to start or only to complete. Every wait makes
  the build longer, so each one needs a cause.

  A unit waits to start for another one for four causes and no other. It calls code that the other makes. It changes a
  result that the other promised. A standing rule puts the other before it, such as the setup of the basic checks
  (Plans/Automated_Testing_System.md#ATS-407) or a driver (PWIZ-117). Or both change one file that cannot be divided;
  where a file can be divided, a unit waits for one of the other causes, never only because both change the same file.
  A unit that can be built beside another one, but has a check or a journey that needs the result of that one, waits
  only to complete. Beside every WorkNode that waits, the plan names the cause: the function, the promise, the rule or
  the file for a wait to start, the check or the journey for a wait to complete. A wait without such a name comes out
  before the plan freezes.

  Where two groups of units need nothing from each other beyond what already stands, the plan makes them two strands,
  gives each its own files and joins them in one later unit. A file that both strands would change, such as a style
  sheet or a list of packages, is planned away: what both need in it is made in one unit before them, what one strand
  needs goes into a file of that strand, and what fits only into the common file goes into the unit that joins them.

  Two units that change one file are put in order without another cause only where that file cannot be divided. There
  are two such files. One is an old file of an existing project that cannot be divided without moving old code, which
  PWIZ-118 allows only for a failing example. The other is a file the user asked for as one file, such as a script:
  there the file is the product. The plan names the file as the reason, and for the second kind the user's words too. A
  file the product only happens to have, such as the style sheet of a website, is neither.

  Code that two parts need gets a file of its own, and the plan names the file, the exact function and the unit that
  makes it. It is made once, before every unit that uses it. The first unit that needs it makes it when each of the
  others waits to start for that unit for another cause too. Otherwise a unit of its own makes it before all of them,
  so that no strand waits for another one because of it. The units that use it never change what it does, and each
  lists it on its must-call list (PWIZ-130). The file of one part's own rules is no place for it, because then the
  other part hangs on every change there. A later unit that needs the function to do something else changes a promise of the unit
  that made it, so it waits to start for that unit and for every other unit that calls the function as it was, and
  the plan names the promise.
  A wall of PWIZ-118 stays a wall: the file lies where both parts may call it, and the place that holds only types and
  contracts holds no function. Where no such place exists, one side asks the other at run time.

  The planning run settles all this without a question to the user (PWIZ-115). How a wait becomes an order between
  requests is owned by Plans/Plan_To_Node_Compilation.md#PNC-016.
gui_related: false
gui_classification_reason: Order and files of the units are planning output shown in the existing plan review.
split_recommended: false
depends_on: [PWIZ-115, PWIZ-117, PWIZ-118, PWIZ-130]
unblocks: []
acceptance_criteria:
  - "The list of goods stands. The rules for an order have one file and one page, the rules for the goods another file and page, and neither calls the other. The plan shows two strands that start together and one later unit that joins them. Wrong: a unit of the goods waits to start for a unit of the orders and calls nothing of it, because both change one style sheet."
  - "The member page is built beside the list and the form, each in files of its own. Its journey goes through all three, so it completes after both, and the plan names that journey. Wrong: the page starts only after both, or its wait is struck because it calls none of their code."
  - "A unit that calls another unit's function waits to start for it, and the plan names the function with its file beside it. A unit that changes a refusal another unit promised waits to start for that unit, and the plan names the promise. Wrong: the plan says only that the one comes after the other."
  - "Orders and goods both refuse a text of more than 80 characters. The plan names one file for this, the function and the unit that makes it, before both. Wrong: the function lies in the file with the rules for the goods, so the orders read a file that is being changed beside them, or each part writes its own."
  - "The page that changes an order opens it with a function of the page that takes orders, so its unit waits for that one anyway. Both also write a price in the same way. The unit of the page that takes orders makes the file with that function, and no unit is added for it. When the page of the goods, which waits for neither, writes prices too, a unit of its own makes the file before all three. Wrong: the page of the goods waits for the orders only because the price is written there."
  - "Orders and goods each need one more package in the project's list of packages. One unit before them adds both, and they start together. Wrong: the second waits to start for the first because of the list."
  - "Two faults of an existing project sit in one old file. The two units are put in order and the plan names the file. Wrong: both change the file at the same time, or the file is divided for this without a failing example."
  - "The user asks for one script in one file, with two subcommands that need nothing from each other. The script stays one file, its two units stand in order, and the plan names the file and the user's words. Wrong: the plan makes more files that nobody asked for, or names a function as the reason that neither of them calls. The style sheet of a website is no such file, and each strand gets its own."
  - "A later unit raises the limit of 80 characters in the shared function and calls that function itself. It waits to start for the unit that made it and for the orders and the goods, which call it too. Wrong: it waits for every unit that calls the function, itself included, and never starts."
  - "The first feature unit waits to start for the setup of the basic checks although it calls nothing of it, and the plan names that rule. Wrong: they start together."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: needless_chain_or_shared_file_race
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Planning_Wizard.md, Plans/Plan_To_Node_Compilation.md]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Two rules for cutting work from the rehearsal of the second kit, 2026-12-23 (pm-mail 1223112839-406f, /mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/change-b/kit2-two-rules.txt). Both come from reading that plan. No build has yet shown how much time they save."
  - "Second reading of plan change B, 2026-12-23, points 11 and 16 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/change-b/read-2/RULINGS-2.md)"
preserved_exact_tokens:
  - "never only because both change the same file"
  - "strands"
  - "a file of its own"
negative_constraints:
  - Do not let a unit wait to start for another one without the name of the function, the promise, the standing rule or the one file that cannot be divided.
  - Do not let a unit wait to complete for another one without the name of the check or the journey that needs its result.
  - Do not let two units that may run at the same time change one file.
  - Do not put code that two parts need into the file of one part's own rules.
  - Do not ask the user about strands or files.
owner_hints: [Plans/Planning_Wizard.md, Plans/Plan_To_Node_Compilation.md]
```

ContractRef: ContractName:Plans/Planning_Wizard.md#PWIZ-117, ContractName:Plans/Planning_Wizard.md#PWIZ-118, ContractName:Plans/Planning_Wizard.md#PWIZ-130, ContractName:Plans/Automated_Testing_System.md#ATS-407, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-016, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-042
