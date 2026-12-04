# Planning Ledger System

> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: "Puppet Master" only. This document owns the planning ledger system boundary; it does not make ledger records canonical product prose.

## 0. Scope

This document is the canonical owner for the Bootstrap Planning Ledger, the Native Ledger Service runtime contract, the Assistant Deep Plan run-scoped ledger profile defined in Section 4, compact operating surfaces, per-turn ledger protocol, ledger source-lineage preservation, and ledger-to-Plan compilation boundary.

The ledger exists to preserve planning/source memory during long feature-spec conversations. Canonical product/build truth remains in live non-pipeline `Plans/**` docs after compilation.

ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## 1. Architecture Summary

The planning system has three incarnations:

1. Bootstrap Ledger: file-backed JSONL/JSON under `Plans/ledgers/v2/`.
2. Native Ledger Service: the finished-product Puppet Master runtime contract for service/API or storage-backed ledger persistence, with implementation required to conform to PLS-015.
3. Assistant Deep Plan profile: the run-scoped native ledger described in Section 4, bound to one Assistant Plan identity and version, used only by Deep Plan strategies and never by a regular Assistant Plan.

All three incarnations use `design_atom` records during conversation. The bootstrap and native incarnations compile accepted atoms into PlanUnits only when the user asks to compile; the Assistant Deep Plan profile compiles into one Plan document revision and defers scoped PlanUnit materialization to Build approval under `Plans/Plan_Document_System.md`.

The active bootstrap ledger format is machine-first: append-only JSONL event and record streams plus compact JSON projections. Markdown may exist as a debug export only and does not replace active JSONL/JSON state.

ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_Document_System.md

## 2. PlanUnits

### PLS-001 - Ledger Authority Boundary

```yaml
plan_unit_id: PLS-001
unit_type: constraint
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: The Bootstrap Planning Ledger is durable planning/source state for feature-spec conversations. It is not assistant memory, not Plan Mode, and not canonical Plans prose. Canonical product/build truth remains live non-pipeline Plans docs after compilation.
gui_related: false
gui_classification_reason: Ledger authority and source/canon boundaries are backend/governance behavior, not GUI or visual presentation.
depends_on: []
unblocks: [PLS-002, PLS-005, BPM-001]
acceptance_criteria:
  - Ledger records can be cited as source_lineage without being treated as canonical product prose.
  - Compiled PlanUnits point canonical evidence at live Plans docs, not ledgers or source shards.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - Ledger health reports for open blockers and unresolved contradictions.
risk_class: governance_boundary
reasoning_tier: standard
context_scope: repo
implementation_surfaces: [Plans/ledgers/v2, Plans/bootstrap, Plans/*.md]
node_compile_hint: {mode: index_only, create_worknodes: false}
source_lineage:
  - pldg-20260703-001-feature-intake:atom-0002
  - pldg-20260610-001-ledger-plan-system:atom-0001
  - pldg-20260610-001-ledger-plan-system:atom-0016
  - pldg-20260610-001-ledger-plan-system:atom-0009
  - pldg-20260610-001-ledger-plan-system:dec-0001
  - source_ref:chat:design-discussion
source_atom_ids:
  - atom-0002
preserved_exact_tokens: ["assistant memory", "Plan Mode", "Plans/**", "source_evidence", "canonical_evidence", "process_evidence", "governance_evidence", "live non-pipeline Plans docs", "This is a conversational design/spec thread, not a Goal run.", "Do not write canonical Plans yet.", "Do not write canonical Plans until Jared explicitly asks to compile the ledger."]
negative_constraints:
  - Do not confuse the ledger with the actual chat memory system.
  - Do not treat the ledger as canonical product prose.
  - Do not point canonical evidence at ledgers, shards, pipeline/process artifacts, or governance bundles.
  - Do not recreate the removed legacy Iced app.
owner_hints: [Plans/Planning_Ledger_System.md]
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_Document_System.md

### PLS-002 - Bootstrap And Native Incarnations

```yaml
plan_unit_id: PLS-002
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: The Bootstrap Ledger and the Native Ledger Service are two incarnations of one planning-ledger standard. Bootstrap uses repo files now; the finished-product native service/API or storage-backed implementation conforms to the strict PLS-015 runtime contract and preserves import/export compatibility for append logs, records, projections, source-lineage, exact-token fields, and currentness receipts.
gui_related: false
gui_classification_reason: Storage/service architecture is not GUI implementation work.
depends_on: [PLS-001]
unblocks: [PLS-003, PLS-004, BPM-001]
acceptance_criteria:
  - Bootstrap records can be imported into the native service without losing record identity, source refs, decisions, questions, blockers, corrections, or gui_related classification.
  - Native export can reconstruct the bootstrap concepts needed for audit or migration.
  - PLS-015 defines the current Native Ledger Service API, atomic turn-write, CAS, idempotency, recovery, compaction, import/export, and ledger_sync_blocked clearance contract.
validation_surfaces:
  - Ledger schema validation.
  - Native Ledger Service runtime contract validation.
risk_class: migration_compatibility
reasoning_tier: standard
context_scope: repo_to_native
implementation_surfaces: [Plans/ledgers/v2, Plans/Planning_Ledger_System.md, Plans/prd_planning_runtime_contracts.json]
node_compile_hint: {mode: native_ledger_contract, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0002
  - pldg-20260610-001-ledger-plan-system:atom-0012
  - pldg-20260610-001-ledger-plan-system:dec-0001
  - source_ref:chat:design-discussion
preserved_exact_tokens: ["Bootstrap Ledger", "Native Ledger Service", "import/export", "pldg-YYYYMMDD-NNN-<slug>", "ledger_registry.json"]
negative_constraints: []
owner_hints: [Plans/Planning_Ledger_System.md]
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

### PLS-003 - Machine-First Bootstrap Record Set

```yaml
plan_unit_id: PLS-003
unit_type: decision
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: Bootstrap ledger state uses JSONL append logs and JSON state projections. Source shards preserve exact source/history for recovery, audit, and migration; shards are cold source/history, not the active operating interface.
gui_related: false
gui_classification_reason: File format and source-history boundaries are not GUI work.
depends_on: [PLS-002]
unblocks: [PLS-004, PLS-006]
acceptance_criteria:
  - A v2 ledger contains manifest, events, records, state, validation, indexes, and source_shards locations.
  - The normal resume surface is compact JSON state, not a full event-log read.
validation_surfaces:
  - JSON syntax validation.
  - Ledger health checks.
risk_class: data_integrity
reasoning_tier: standard
context_scope: repo
implementation_surfaces: [Plans/ledgers/v2/*/manifest.json, Plans/ledgers/v2/*/events.jsonl, Plans/ledgers/v2/*/records, Plans/ledgers/v2/*/state, Plans/ledgers/v2/*/source_shards]
node_compile_hint: {mode: source_memory_only, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0003
  - pldg-20260610-001-ledger-plan-system:atom-0005
  - pldg-20260610-001-ledger-plan-system:dec-0002
  - source_ref:chat:design-discussion
preserved_exact_tokens: ["JSONL", "JSON projections", "Markdown debug export", "source_shards", "cold source/history", "active state projections"]
negative_constraints:
  - Do not create another Markdown working_ledger.md as the active format.
  - Sharding alone must not become the active working interface.
compatibility_only_notes:
  - Legacy working_ledger.md files are source-lineage/debug material only.
owner_hints: [Plans/Planning_Ledger_System.md]
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md

### PLS-004 - Compact Operating Surface

```yaml
plan_unit_id: PLS-004
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: Agents continue a ledger from compact operating views and capsules by default. The normal read set is ledger_registry.json, state/handoff.json, state/current.json, state/open_items.json, state/operating_capsule.json, and any explicitly allowed queue/record files named by the capsule.
gui_related: false
gui_classification_reason: Agent resume protocol is not GUI or visual implementation work.
depends_on: [PLS-003]
unblocks: [PLS-006, BPM-001]
acceptance_criteria:
  - A lower-quality agent can resume from compact projections without reading full events.jsonl or source_shards.
  - The operating capsule names allowed reads, allowed writes, and forbidden governance outputs.
validation_surfaces:
  - Ledger health projections.
  - Manual compile review.
risk_class: context_budget
reasoning_tier: standard
context_scope: single_ledger
implementation_surfaces: [Plans/ledgers/v2/*/state/current.json, Plans/ledgers/v2/*/state/handoff.json, Plans/ledgers/v2/*/state/open_items.json, Plans/ledgers/v2/*/state/operating_capsule.json]
node_compile_hint: {mode: index_resume_surface, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0004
  - pldg-20260610-001-ledger-plan-system:dec-0003
  - source_ref:chat:design-discussion
preserved_exact_tokens: ["operating capsule", "state/current.json", "state/handoff.json", "state/open_items.json"]
negative_constraints:
  - Do not require agents to read the whole ledger to continue.
owner_hints: [Plans/Planning_Ledger_System.md]
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/bootstrap/Bootstrap_Planning_Workflow.md

### PLS-005 - Design Atom Lifecycle And Exact Preservation

```yaml
plan_unit_id: PLS-005
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: Conversational planning captures neutral design_atom records. The compiler converts accepted atoms into PlanUnits later. Ledger records preserve exact field names, examples, negative constraints, compatibility-only notes, stale/retired notes, owner hints, user corrections, and agent-inferred gui_related true/false.
gui_related: false
gui_classification_reason: Metadata and preservation rules are not GUI implementation work.
depends_on: [PLS-001, PLS-003]
unblocks: [PDS-002, PDS-003, PNC-005]
acceptance_criteria:
  - Every new or updated design atom includes gui_related true/false.
  - Accepted corrections survive compilation into PlanUnits or explicit dispositions.
validation_surfaces:
  - Ledger schema validation.
  - PlanUnit coverage review.
risk_class: source_loss
reasoning_tier: standard
context_scope: ledger_to_plan
implementation_surfaces: [Plans/ledgers/v2/*/records/design_atoms.jsonl, Plans/ledgers/v2/*/records/corrections.jsonl, Plans/*.md]
node_compile_hint: {mode: planunit_source_lineage, create_worknodes: false}
source_lineage:
  - pldg-20260703-001-feature-intake:atom-0004
  - pldg-20260610-001-ledger-plan-system:atom-0006
  - pldg-20260610-001-ledger-plan-system:atom-0008
  - pldg-20260610-001-ledger-plan-system:atom-0032
  - pldg-20260610-001-ledger-plan-system:corr-0003
  - source_ref:chat:design-discussion
  - source_ref:chat:user-gui-classification-correction
source_atom_ids:
  - atom-0004
preserved_exact_tokens: ["design_atom", "PlanUnit", "obligation", "negative constraints", "compatibility-only", "stale/retired", "owner hints", "user corrections", "gui_related", "GUI", "UI", "icons", "SVGs", "images", "true", "false", "Automatically classify every design atom as gui_related true or false.", "The user does not need to label GUI work.", "Mark true for GUI/UI/screens/pages/panels/forms/layout/styling/components/icons/SVGs/images/screenshots/user-visible visual presentation."]
negative_constraints:
  - Do not prematurely treat every discussion point as a transfer obligation.
  - Do not require the user to declare whether an item is GUI-related.
  - Do not use a granular surface taxonomy for the bootstrap standard; use a simple boolean.
owner_hints: [Plans/Planning_Ledger_System.md, Plans/Plan_Document_System.md, Plans/Plan_To_Node_Compilation.md]
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Plan_To_Node_Compilation.md

### PLS-006 - Per-Turn Update Protocol

```yaml
plan_unit_id: PLS-006
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: After every substantive ledger conversation turn, append one event, upsert affected records, update questions/blockers/corrections, and rewrite state/current.json, state/handoff.json, state/open_items.json, and state/compile_queue.json projections. Multiple simultaneous ledgers are tracked by stable ledger_id values in ledger_registry.json.
gui_related: false
gui_classification_reason: Conversation-state persistence is not GUI implementation work.
depends_on: [PLS-002, PLS-003, PLS-004]
unblocks: [BPM-001, BPM-002]
acceptance_criteria:
  - events.jsonl records the turn-level history.
  - records/*.jsonl captures durable planning state.
  - state/handoff.json remains sufficient for transfer.
validation_surfaces:
  - JSON syntax validation.
  - Ledger health summary counts.
risk_class: continuity
reasoning_tier: standard
context_scope: single_ledger
implementation_surfaces: [Plans/ledgers/v2/ledger_registry.json, Plans/ledgers/v2/*/events.jsonl, Plans/ledgers/v2/*/records, Plans/ledgers/v2/*/state]
node_compile_hint: {mode: ledger_maintenance, create_worknodes: false}
source_lineage:
  - pldg-20260703-001-feature-intake:atom-0003
  - pldg-20260610-001-ledger-plan-system:atom-0007
  - pldg-20260610-001-ledger-plan-system:atom-0012
  - source_ref:chat:design-discussion
source_atom_ids:
  - atom-0003
preserved_exact_tokens: ["events.jsonl", "records/*.jsonl", "state/current.json", "state/handoff.json", "state/open_items.json", "state/compile_queue.json", "pldg-YYYYMMDD-NNN-<slug>", "ledger_registry.json", "After each substantive turn, update:", "touched records/*.jsonl"]
negative_constraints: []
owner_hints: [Plans/Planning_Ledger_System.md]
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md

### PLS-007 - Owner Ambiguity And Evidence Classes

```yaml
plan_unit_id: PLS-007
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: Owner ambiguity is normal during planning. The ledger captures candidate owners, consumer docs, evidence, and adjudication rules; compile agents resolve ordinary row-level placement by evidence and deterministic policy, asking Jared only for a true product decision.
gui_related: false
gui_classification_reason: Owner adjudication is planning/governance behavior, not GUI work.
depends_on: [PLS-001, PLS-005]
unblocks: [PDS-005, BPM-004]
acceptance_criteria:
  - Ambiguous placement records include candidate owners and adjudication evidence.
  - Ordinary owner ambiguity does not block compilation when a safe target owner is known.
validation_surfaces:
  - Compile queue owner_adjudication_status.
  - PlanUnit source_lineage and owner_hints.
risk_class: owner_drift
reasoning_tier: standard
context_scope: cross_doc
implementation_surfaces: [Plans/ledgers/v2/*/state/compile_queue.json, Plans/*.md]
node_compile_hint: {mode: owner_route_metadata, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0010
  - pldg-20260610-001-ledger-plan-system:atom-0009
  - source_ref:chat:design-discussion
preserved_exact_tokens: ["candidate owners", "consumer docs", "owner adjudication", "source_evidence", "canonical_evidence", "process_evidence", "governance_evidence"]
negative_constraints:
  - Do not blindly trust queued owner hints as authority.
  - Do not block on ordinary row-level owner ambiguity.
owner_hints: [Plans/Planning_Ledger_System.md, Plans/Plan_Document_System.md]
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_Document_System.md

### PLS-008 - Planning Wizard And Goal Integration

```yaml
plan_unit_id: PLS-008
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: Future Planning Wizard planning uses native Goal Mode invisibly to transfer ledgers to Plans, convert Plans to future work-node artifacts after the compiler contract exists, and audit. Assistant chat may invoke Goal Mode visibly for arbitrary execution tasks. Chain Wizard remains a retired compatibility/source-lineage name, not current product terminology.
gui_related: false
gui_classification_reason: Goal orchestration policy is not itself GUI implementation work.
depends_on: [PLS-001, PLS-002, PNC-001]
unblocks: [BPM-002, PNC-006]
acceptance_criteria:
  - Planning Wizard/native Goal integration respects the ledger-to-Plan and Plan-to-node boundaries.
  - Visible Assistant Goal Mode remains available for user-directed long-running execution tasks.
validation_surfaces:
  - Future Planning Wizard integration tests.
  - Plan_To_Node_Compilation boundary checks.
risk_class: execution_boundary
reasoning_tier: standard
context_scope: native_future
implementation_surfaces: [future Planning Wizard, future Goal Mode service, Plans/Plan_To_Node_Compilation.md]
node_compile_hint: {mode: future_native_integration, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0029
  - source_ref:chat:design-discussion
preserved_exact_tokens: ["Planning Wizard", "Chain Wizard", "native Goal Mode", "ledger-to-Plans", "Plans to work nodes", "audit"]
negative_constraints:
  - Do not use Chain Wizard as current product terminology.
compatibility_only_notes:
  - Chain Wizard is retained only for historical migration, source-lineage, and compatibility search.
stale_retired_dispositions:
  - Chain Wizard is retired as current product/workflow terminology; current prose uses Planning Wizard.
owner_hints: [Plans/Planning_Ledger_System.md, Plans/Plan_To_Node_Compilation.md]
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_To_Node_Compilation.md


### PLS-009 - Bootstrap Ledger Directory And Record Contract

```yaml
plan_unit_id: PLS-009
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: >-
  Every bootstrap ledger directory has a deterministic file layout: manifest.json,
  events.jsonl, records/design_atoms.jsonl, records/decisions.jsonl,
  records/questions.jsonl, records/blockers.jsonl, records/corrections.jsonl,
  state/current.json, state/handoff.json, state/open_items.json,
  state/compile_queue.json, state/operating_capsule.json,
  validation/ledger_health.json, indexes/, and source_shards/. The registry entry
  points to the ledger handoff file and records status, phase, canonical targets,
  and resume path.
gui_related: false
gui_classification_reason: File layout and machine-state contracts are not GUI work.
depends_on: [PLS-002, PLS-003, PLS-004]
unblocks: [PLS-006, BPM-001, BPM-002]
acceptance_criteria:
  - A new feature ledger can be created from the contract without reading an old working_ledger.md.
  - Every required stream/projection file exists before an agent claims a ledger is usable.
  - Registry, manifest, compile queue, and handoff paths agree on the same ledger_id and phase.
validation_surfaces:
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/<ledger_id>
  - JSON/JSONL syntax validation.
risk_class: bootstrap_operability
reasoning_tier: standard
context_scope: single_ledger
implementation_surfaces: [Plans/ledgers/v2/README.md, Plans/ledgers/v2/ledger_registry.json, Plans/ledgers/v2/*/manifest.json, Plans/ledgers/v2/*/events.jsonl, Plans/ledgers/v2/*/records, Plans/ledgers/v2/*/state, Plans/ledgers/v2/*/validation]
node_compile_hint: {mode: ledger_file_contract, create_worknodes: false}
source_lineage:
  - pldg-20260703-001-feature-intake:atom-0001
  - pldg-20260610-001-ledger-plan-system:atom-0035
  - source_ref:chat:implementation-readiness-review
source_atom_ids:
  - atom-0001
preserved_exact_tokens: ["manifest.json", "events.jsonl", "records/design_atoms.jsonl", "records/decisions.jsonl", "records/questions.jsonl", "records/blockers.jsonl", "records/corrections.jsonl", "state/current.json", "state/handoff.json", "state/open_items.json", "state/compile_queue.json", "state/operating_capsule.json", "validation/ledger_health.json", "ledger_registry.json", "Use the PM Bootstrap Planning Ledger for this feature.", "Feature: <feature name>", "Create a new v2 ledger under Plans/ledgers/v2/ with ledger_id pldg-YYYYMMDD-NNN-<slug>.", "Once the ledger is initialized, ask me what we are working on and begin the planning conversation."]
negative_constraints:
  - Do not treat legacy working_ledger.md files as the v2 active ledger format.
owner_hints: [Plans/Planning_Ledger_System.md, Plans/bootstrap/Bootstrap_Planning_Workflow.md]
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/bootstrap/Bootstrap_Planning_Workflow.md

### PLS-010 - Bootstrap Ledger Validator And Projection Contract

```yaml
plan_unit_id: PLS-010
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: The bootstrap ledger validator must fail on structural drift, including invalid JSON/JSONL, missing required files, duplicate record IDs, manifest count mismatch, current/handoff/health disagreement, stale last-event cursors, missing gui_related booleans, compile queue/source atom mismatch, PlanUnit YAML parse errors, duplicate YAML keys, PlanUnit schema misses, and missing governance registration for canonical targets. Standard plan run-gates intentionally exclude the full bootstrap-ledger matrix; the dedicated `validate-bootstrap-ledgers` smoke check validates every selected `Plans/ledgers/v2/pldg-*` ledger, including historical sealed ledgers.
gui_related: false
gui_classification_reason: Validator behavior is not GUI implementation work.
depends_on: [PLS-005, PLS-006, PLS-009, PDS-003]
unblocks: [BPM-003, BPM-005]
acceptance_criteria:
  - Validator output reports exact errors and warnings instead of allowing false completion.
  - Validator checks canonical targets against sharding_config, Spec_Lock, and plan_graph coverage after seal.
  - Duplicate PlanUnit YAML keys are rejected so overwritten fields cannot hide drift.
validation_surfaces:
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/<ledger_id>
  - python3 scripts/pm-plans-verify.py validate-bootstrap-ledgers
  - python3 scripts/pm-shard-plans.py --check
risk_class: false_completion
reasoning_tier: high
context_scope: ledger_and_governance
implementation_surfaces: [scripts/pm-bootstrap-ledger-validate.py, scripts/pm-plans-verify.py, Plans/ledgers/v2/schemas/plan_unit.schema.json, Plans/sharding_config.json, Plans/Spec_Lock.json, Plans/plan_graph.json]
node_compile_hint: {mode: validator_contract, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0036
  - source_ref:chat:implementation-readiness-review
preserved_exact_tokens: ["duplicate YAML keys", "manifest count mismatch", "current/handoff/health disagreement", "last_event_id", "gui_related", "validate-bootstrap-ledgers", "sharding_config", "Spec_Lock", "plan_graph"]
negative_constraints:
  - Do not rely on ordinary plan gates alone to prove ledger/PlanUnit health.
  - Do not treat run-gates as proof that every historical bootstrap ledger validates.
owner_hints: [Plans/Planning_Ledger_System.md, Plans/Plan_Document_System.md]
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_Document_System.md

## Ledger Compile Addendum - pldg-20260616-002

### PLS-011 - Compile Queue Fidelity And Governance-Seal Boundary

```yaml
plan_unit_id: PLS-011
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: >-
  A v2 ledger compile queue must preserve accepted atom dispositions, target owner docs, compile_queue.items, candidate_compile_plan, compiled_plan_unit_ids, duplicate/deferred/non-applicable rationale, validation commands, and governance status without writing Spec_Lock, generated shards, evidence bundles, plan_graph, auto_decisions, WorkNodes, NodeSeeds, executable queues, final node manifests, final build tasks, or production build tasks during ordinary ledger-to-Plans compile. After canonical docs and allowed plan indexes change, the ledger status is compiled pending governance seal until an explicit seal phase refreshes governance artifacts; Bootstrap_Planning_Migration/BPM-005 owns governance seal timing while this PlanUnit owns compile-queue fidelity and ledger status projection. Compile-readiness projections may record accepted recommendations, no remaining open design questions, and live repo backlink audit requirements, but they must not treat plan-compile readiness as direct code implementation readiness.
gui_related: false
gui_classification_reason: Compile queue fidelity and governance seal state are planning/governance metadata, not GUI behavior.
depends_on:
  - PLS-009
  - PLS-010
  - BPM-005
unblocks: []
acceptance_criteria:
  - Compile queue state records per-atom dispositions, compile_queue.items, candidate_compile_plan, compiled PlanUnit ids, and compiled_plan_unit_ids.
  - Duplicate, deferred, and non-applicable atoms preserve rationale instead of disappearing.
  - Ordinary compile does not update Spec_Lock, shards, evidence bundles, plan_graph, auto_decisions, WorkNodes, NodeSeeds, executable queues, final node manifests, final build tasks, or production build tasks.
  - Governance status is pending_seal after canonical docs or allowed plan indexes change.
  - Compile readiness can record accepted recommendations, no remaining open design questions, and live repo backlink audit requirements without implying code implementation readiness.
validation_surfaces:
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/<ledger_id>
  - python3 scripts/pm-plan-index.py validate
risk_class: compile_queue_false_completion
reasoning_tier: high
context_scope: bootstrap_ledger_compile_queue
implementation_surfaces:
  - Plans/Planning_Ledger_System.md
  - Plans/ledgers/v2/*/state/compile_queue.json
  - Plans/ledgers/v2/*/records/design_atoms.jsonl
  - Plans/ledgers/v2/*/manifest.json
  - Plans/Bootstrap_Planning_Migration.md
node_compile_hint:
  mode: compile_queue_fidelity
  create_worknodes: false
source_lineage:
  - pldg-20260703-001-feature-intake:atom-0002
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0085
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0086
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0096
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0099
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0104
  - pldg-20260616-002-orchestrator-goal-runtime-flow:dec-0016
  - pldg-20260616-002-orchestrator-goal-runtime-flow:dec-0027
  - pldg-20260616-002-orchestrator-goal-runtime-flow:dec-0029
source_atom_ids:
  - atom-0002
preserved_exact_tokens:
  - "compile_queue"
  - "compile_queue.items"
  - "candidate_compile_plan"
  - "compiled PlanUnit ids"
  - "compiled_plan_unit_ids"
  - "ledger-to-Plans compile"
  - "accepted"
  - "no remaining open design questions"
  - "live repo backlink audit"
  - "pending governance seal"
  - "Bootstrap_Planning_Migration"
  - "BPM-005"
  - "Spec_Lock"
  - "generated shards"
  - "evidence bundles"
  - "plan_graph"
  - "auto_decisions"
  - "WorkNodes"
  - "NodeSeeds"
  - "executable queues"
  - "final build tasks"
  - "Do not write canonical Plans yet."
  - "Do not write canonical Plans until Jared explicitly asks to compile the ledger."
  - "Do not create or update Plans/.plan_index, WorkNodes, NodeSeeds, executable queues, Spec_Lock, shards, evidence, plan_graph, or auto_decisions."
negative_constraints:
  - Do not mark a ledger sealed during ordinary compile.
  - Do not create executable build tasks before the WorkNode compiler contract exists.
  - Do not create fake compiled_plan_unit_ids before Plans are compiled.
  - Do not create executable WorkNodes or NodeSeeds during ledger compile.
  - Do not skip the live repo backlink audit at compile time.
  - Do not treat plan-compile readiness as direct code implementation readiness.
  - Do not recreate the removed legacy Iced app.
owner_hints:
  - Plans/Planning_Ledger_System.md
  - Plans/Plan_Document_System.md
  - Plans/Bootstrap_Planning_Migration.md
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## Semantic Audit Closure Addendum - 2026-06-17

### PLS-012 - Semantic Closure Registry And Reopen Contract

```yaml
plan_unit_id: PLS-012
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: >-
  Deep semantic audit and repair cycles use the global semantic closure registry,
  Plans/.audits/_semantic_closure_registry.jsonl, to make audit
  findings durable across runs. Registry rows preserve closure_id, finding_key,
  finding_family, ledger_id, audit_ids, source_atom_ids, plan_unit_ids,
  owner_docs, consumer_docs, detail_keys, exact_tokens, closure_status,
  closure_evidence, closure_reason, hashes, created_at, updated_at,
  closed_by_audit_id, and reopen_conditions. Audit findings carry
  repair_required:boolean and finding_level:blocker|warning|observation.
  BLOCKED is reserved for repair_required=true findings, validator failures or
  validator state mutation, forbidden artifacts, or required user decisions.
  PASS_WITH_WARNINGS is terminal when all findings have repair_required=false;
  PASS means no findings. Audits read the registry before emitting new semantic
  risks; if an unchanged finding is already closed with valid evidence and
  hashes, the audit classifies it as previously_closed with repair_required=false
  rather than a new warning. A finding reopens only when the source atom hash,
  PlanUnit hash, owner evidence hash, or closure evidence hash changes, or when
  the current closure_status is blocked_requires_user_decision or reopened.
  Before semantic review, each audit writes audit_scope_manifest.jsonl with
  stable check_id rows for every compiled atom detail, compile target,
  added/changed PlanUnit claim, reciprocal source_lineage claim,
  owner/consumer route, schema/contract identity, depends_on/unblocks edge,
  synchronized ledger projection field, index/governance check, and
  forbidden-artifact check. Audit completion requires every manifest row to be
  classified. Every emitted audit finding carries finding_family, ledger_id,
  source_atom_ids, plan_unit_ids, owner_docs, detail_keys, exact_tokens,
  repair_required, finding_level, and deterministic sfk finding_key; audit-id,
  row-number, or prose-order keys are invalid.
  Audits record subject_ref as the latest substantive commit touching live
  Plans, target-ledger governing state, .plan_index, governance, or process
  scripts, excluding Plans/.audits/** and closure-registry-only or hygiene
  commits; HEAD is recorded separately as observation_ref. Ledger latest_audit_*
  tracks the latest state-certifying audit or repair that changed or validated
  canonical Plans, ledger governing state, index, or governance. Audit-only
  observations and hygiene repairs do not stale or restamp ledger projections.
  Deep audits may schema-check prior audit artifacts but must not emit
  semantic/currentness findings about old report wording, review/commit text, or
  missing pointers to audit-only runs. Chat-sourced semantic closure support is
  recorded as source-lineage process support unless a v2 ledger atom or decision
  explicitly owns it. Before editing, repair writes repair_impact_matrix.jsonl
  mapping every actionable finding to synchronized files, PlanUnits, schemas,
  dependency edges, owner refs, ledger projection fields, index artifacts, and
  governance artifacts. Repair then runs an internal post-repair semantic audit
  over the original audit scope plus every impact row, adds any newly discovered
  actionable findings to the same scope/impact set, and continues repair until
  repair_required_count is zero or a true user decision is required. Passing
  validators alone are not semantic closure. Only after internal closure may
  repair update the global registry, regenerate PlanUnit indexes or governance
  artifacts, seal governance, or write REPAIR_CERTIFICATION.md.
gui_related: false
gui_classification_reason: Audit closure durability and reopen policy are process/governance behavior, not GUI implementation work.
depends_on:
  - PLS-005
  - PLS-010
unblocks:
  - PDS-014
acceptance_criteria:
  - The global closure registry exists at Plans/.audits/_semantic_closure_registry.jsonl.
  - Deep audits treat unchanged closed findings as previously_closed, not new semantic_risks.
  - Every new audit finding records repair_required:boolean and finding_level:blocker|warning|observation.
  - audit_scope_manifest.jsonl exists before semantic review and has stable check_id coverage for compiled atom details, compile targets, PlanUnit claims, reciprocal source_lineage, owner/consumer routes, schema identity, dependency edges, ledger projections, index/governance checks, and forbidden-artifact checks.
  - Audit completion requires every audit_scope_manifest.jsonl row to be classified.
  - Every audit finding carries finding_family, ledger_id, source_atom_ids, plan_unit_ids, owner_docs, detail_keys, exact_tokens, repair_required, finding_level, and deterministic sfk finding_key.
  - PASS_WITH_WARNINGS is terminal when every finding has repair_required=false.
  - subject_ref excludes Plans/.audits/** and closure-registry-only or hygiene commits; observation_ref records HEAD separately.
  - latest_audit_* projections track only state-certifying audits or repairs, not audit-only observations or hygiene repairs.
  - Planning Wizard, PlanCompile, and WorkNode audit findings reuse closed registry rows when evidence has not changed.
  - Reopen decisions are based on changed source atom, PlanUnit, owner evidence, or closure evidence hashes, or on blocked/reopened closure status.
  - Closure rows preserve the allowed statuses repaired, false_positive, explicitly_deferred, source_lineage_only, not_for_plan, stale_retired, blocked_requires_user_decision, and reopened.
  - Chat-sourced closure-support PlanUnits are not represented as outputs of a target ledger compile unless their source_lineage names that ledger atom or decision.
  - repair_impact_matrix.jsonl exists before repair edits when actionable findings exist and maps synchronized files, PlanUnits, schemas, dependency edges, owner refs, ledger projections, index artifacts, and governance artifacts.
  - Repair runs an internal post-repair semantic audit over the original scope plus impact rows and finishes only with repair_required_count=0 or a true user decision.
  - New repair-discovered actionable findings are added to the same scope/impact set and closed in the same Goal.
  - Registry updates, PlanUnit index regeneration, governance seal, and REPAIR_CERTIFICATION.md happen only after internal semantic closure.
validation_surfaces:
  - python3 scripts/pm-audit-closure.py validate
  - python3 scripts/pm-audit-closure.py validate --audit-dir Plans/.audits/<audit_id> --require-closure-matrix
  - python3 -m unittest tests/test_pm_audit_closure.py
risk_class: repeated_audit_loop
reasoning_tier: high
context_scope: bootstrap_audit_repair
implementation_surfaces:
  - Plans/.audits/_semantic_closure_registry.jsonl
  - Plans/.audits/audit-*/audit_scope_manifest.jsonl
  - Plans/.audits/audit-*/repair_impact_matrix.jsonl
  - Plans/.audits/audit-*/repair_closure_matrix.jsonl
  - Plans/bootstrap/Codex_Prompts.md
  - scripts/pm-audit-closure.py
  - tests/test_pm_audit_closure.py
node_compile_hint:
  mode: audit_registry_process
  create_worknodes: false
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0054
  - source_ref:chat:2026-06-17-semantic-closure-registry-support
preserved_exact_tokens:
  - "semantic closure registry"
  - "Plans/.audits/_semantic_closure_registry.jsonl"
  - "Planning Wizard"
  - "Plan Wizard"
  - "closure_id"
  - "finding_key"
  - "finding_family"
  - "ledger_id"
  - "audit_ids"
  - "source_atom_ids"
  - "plan_unit_ids"
  - "owner_docs"
  - "consumer_docs"
  - "detail_keys"
  - "exact_tokens"
  - "closure_status"
  - "closure_evidence"
  - "closure_reason"
  - "hashes"
  - "created_at"
  - "updated_at"
  - "closed_by_audit_id"
  - "reopen_conditions"
  - "previously_closed"
  - "repair_required"
  - "finding_level"
  - "audit_scope_manifest.jsonl"
  - "check_id"
  - "repair_impact_matrix.jsonl"
  - "REPAIR_CERTIFICATION.md"
  - "subject_ref"
  - "observation_ref"
  - "PASS_WITH_WARNINGS"
  - "source-lineage process support"
compatibility_only_notes:
  - Plan Wizard is a retired compatibility/search term; active audit prose uses Planning Wizard.
stale_retired_dispositions:
  - Plan Wizard is retained only as compatibility/source-lineage terminology and not as the current product name.
negative_constraints:
  - Do not re-emit unchanged closed findings as new warnings.
  - Do not require repair closure rows for previously_closed, exact_present, equivalent_with_evidence, repair_required=false warnings, ordinary validator warnings, or audit-artifact wording.
  - Do not accept audit-specific finding_key values based on audit_id, row number, or prose order.
  - Do not finish an audit with unclassified audit_scope_manifest.jsonl rows.
  - Do not start repair edits before mapping actionable findings in repair_impact_matrix.jsonl.
  - Do not claim repair completion until the internal post-repair semantic audit over original scope plus impact rows reaches repair_required_count=0 or a true user decision.
  - Do not stale ledger latest_audit_* projections because of audit-only observations or hygiene-only commits.
  - Do not hide a finding when source/canonical/owner/closure evidence hashes changed.
  - Do not update the global closure registry, regenerate indexes, seal governance, or write REPAIR_CERTIFICATION.md before internal semantic closure.
  - Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks from audit closure state.
  - Do not place chat-sourced closure-support PlanUnits under a target-ledger compile addendum as though they were compiled from that ledger.
owner_hints:
  - Plans/Planning_Ledger_System.md
  - Plans/Plan_Document_System.md
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_Document_System.md

## 3. Compilation Coverage

| Ledger atom | Disposition |
| --- | --- |
| atom-0001 | PLS-001 |
| atom-0002 | PLS-002 |
| atom-0003 | PLS-003 |
| atom-0004 | PLS-004 |
| atom-0005 | PLS-003 |
| atom-0006 | PLS-005 |
| atom-0007 | PLS-006 |
| atom-0008 | PLS-005 |
| atom-0009 | PLS-001, PLS-007 |
| atom-0010 | PLS-007 |
| atom-0012 | PLS-002, PLS-006 |
| atom-0016 | PLS-001; creation of this owner doc fulfills the broad owner-doc atom. |
| atom-0028 | PLS-001 preserves the stale/retired boundary; BPM-006 owns migration handling. |
| atom-0029 | PLS-008 |
| atom-0032 | PLS-005; PDS-003 and PNC-005 consume it. |
| atom-0035 | PLS-009 |
| atom-0036 | PLS-010 |
| atom-0042 | PLS-001 |
| source_ref:chat:2026-06-17-semantic-closure-registry-support | PLS-012; PDS-014 owns deterministic finding_key and validator-facing closure matrix checks. |

ContractRef: ContractName:Plans/Planning_Ledger_System.md

## Ledger Compile Addendum - pldg-20260617-001-plans-to-code-handoff

### PLS-013 - Implementation Readiness And Doc Impact Matrix Compile Inputs

```yaml
plan_unit_id: PLS-013
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: >-
  A v2 planning ledger may declare implementation_readiness_matrix.json and doc_impact_matrix.json as required compile inputs when a ledger-to-Plans compile must produce implementation-ready PlanUnits and reference coverage. implementation_readiness_matrix maps design areas to required PlanUnits, schemas, fields, acceptance criteria, validators, owner docs, consumer docs, and no-build boundaries. doc_impact_matrix maps primary owner docs, direct consumer docs, reference/index/UI docs, search tokens, required update types, deferred update handling, and per-doc no-update evidence. The ledger remains source/planning memory; canonical truth is established only by live non-pipeline Plans docs and schema drafts after compile.
  The doc_impact_matrix rule forbids owner-only repairs: Do not update only the obvious owner docs while leaving stale references in consumer/index/UI docs.
gui_related: false
gui_classification_reason: Matrix input handling is ledger/process behavior, not GUI implementation.
depends_on: [PLS-010, PDS-015]
unblocks: []
acceptance_criteria:
  - Matrix refs in compact state are treated as required compile inputs when present.
  - Implementation readiness covers PlanUnits, schemas, fields, acceptance, validators, owner/consumer docs, and no-build boundaries.
  - Doc impact covers owner, consumer, reference/index/UI docs, search terms, required updates, no-update evidence, and deferred updates.
  - The ledger remains source memory rather than canonical product prose.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - future bootstrap ledger validate matrix checks
risk_class: vague_compile_output
reasoning_tier: high
context_scope: bootstrap_ledger_compile_inputs
implementation_surfaces: [Plans/Planning_Ledger_System.md, Plans/Plan_Document_System.md]
node_compile_hint: {mode: compile_input_matrix_contract, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0061
  - pldg-20260617-001-plans-to-code-handoff:atom-0062
  - pldg-20260617-001-plans-to-code-handoff:dec-0026
  - pldg-20260617-001-plans-to-code-handoff:corr-0010
preserved_exact_tokens:
  - "implementation_readiness_matrix"
  - "required PlanUnits"
  - "schemas"
  - "fields"
  - "acceptance criteria"
  - "validators"
  - "owner docs"
  - "consumer docs"
  - "no-build boundaries"
  - "doc_impact_matrix"
  - "reference docs"
  - "search tokens"
  - "no-update evidence"
  - "deferred rename"
negative_constraints:
  - Do not compile vague roadmap prose that leaves future agents to infer the contracts.
  - Do not update only obvious owner docs while leaving direct stale references unaccounted for.
owner_hints:
  - Plans/Planning_Ledger_System.md
  - Plans/Plan_Document_System.md
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Plan_Document_System.md


## Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260618-001-prd-planning-wizard` into this existing owner or consumer doc. It does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### PLS-014 - Planning Product Ledger Synchronization And Compile Boundary

```yaml
plan_unit_id: PLS-014
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: 'Every substantive PRD Builder exchange must append an event and update affected PRD atoms, decisions, assumptions, constraints, questions, conflicts, annotations, projections, and handoff state before the turn is complete. Every substantive Planning Wizard exchange must append an event and update topic-scoped planning atoms plus any affected global decisions, constraints, dependencies, invalidations, amendments, questions, and handoff state before the turn is complete. If the required end-of-turn ledger write fails, mark the active thread ledger_sync_blocked and disable topic advance, compile, approval, and downstream handoff until durable synchronization is repaired. The durable PRD ledger is working memory and source lineage; the visible PRD is a versioned human-readable projection of accepted ledger atoms and must not become the only source of truth. Material functional requirements and acceptance criteria receive
  stable identifiers such as FR-001 and AC-001, with stable internal atom IDs and source lineage. Large documents must be divided into bounded, source-addressable slices that preserve page, heading, paragraph, table, image, and offset lineage so agents never need to ingest the entire corpus at once. Each intake subagent emits bounded candidate requirement atoms, source spans, confidence, ambiguity, conflicts, duplicates, and extraction warnings; only the controller or assigned owner may reduce and write the canonical PRD ledger and draft. Conflicting inputs create durable conflict records and are resolved using explicit current user instruction, accepted PRD Builder decisions, source recency/authority, and recorded assumptions; overridden claims remain traceable. Topic agents write topic_id-scoped records into one Planning Run ledger plus global records for cross-topic decisions and constraints, avoiding independent ledgers that can silently disagree.
  The ApprovedPlanPack and frozen canonical PlanUnit and acceptance-unit indexes are Plan Compile authority; the Planning Wizard ledger remains source and reasoning lineage rather than executable canon. After canonical owner and consumer docs are stable, regenerate allowed PlanUnit indexes, then shards, evidence, Spec Lock, plan graph, and governance decisions in the established separate phases. The deep-audit Goal uses many bounded read-only subagents in parallel for atom fidelity, reciprocal lineage, owner routing, changed-doc fidelity, ledger consistency, index/governance, forbidden artifacts, and validator mutability, with the main agent writing audit artifacts. The repair Goal builds a closure matrix only for repair_required=true findings, repairs or adjudicates those actionable rows, updates the semantic closure registry only for actionable closures, uses bounded read-only specialist subagents, and no-ops when no actionable rows exist. Passing validators alone are insufficient when repair_required=true rows remain unclosed. Ledger-to-Plans compilation writes
  or updates canonical Plans and allowed PlanUnit indexes only in their proper phases; it does not start Plan Compile, create WorkNodes, launch GoalRuns, modify implementation code, or start an Orchestrator build.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "Every substantive Planning Wizard exchange appends an event and updates topic-scoped planning atoms plus affected global decisions, constraints, dependencies, invalidations, amendments, questions and handoff state before the turn is complete."
- "When the required end-of-turn ledger write fails, the active thread is marked ledger_sync_blocked and topic advance, compile, approval and downstream handoff stay disabled until durable synchronization is repaired."
- "A topic agent writes topic_id-scoped records into one Planning Run ledger plus global records for cross-topic decisions and constraints, rather than keeping an independent ledger."
- "The ApprovedPlanPack and the frozen canonical PlanUnit and acceptance-unit indexes are the Plan Compile authority, while the Planning Wizard ledger stays source and reasoning lineage rather than executable canon."
- "Reducing and writing the canonical PRD ledger and draft is done only by the controller or the assigned owner, so an intake subagent's output stays bounded to candidate requirement atoms, source spans, confidence, ambiguity, conflicts, duplicates and extraction warnings."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: owner_drift
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Planning_Ledger_System.md
- Plans/PRD_Builder.md
- Plans/assistant-chat-design.md
- Plans/Planning_Wizard.md
- Plans/UI_Command_Catalog.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Plan_Document_System.md
- Plans/00-plans-index.md
- Plans/bootstrap/Codex_Prompts.md
- Plans/bootstrap/Bootstrap_Planning_Workflow.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0010
- pldg-20260618-001-prd-planning-wizard:atom-0011
- pldg-20260618-001-prd-planning-wizard:atom-0012
- pldg-20260618-001-prd-planning-wizard:atom-0023
- pldg-20260618-001-prd-planning-wizard:atom-0025
- pldg-20260618-001-prd-planning-wizard:atom-0032
- pldg-20260618-001-prd-planning-wizard:atom-0034
- pldg-20260618-001-prd-planning-wizard:atom-0035
- pldg-20260618-001-prd-planning-wizard:atom-0054
- pldg-20260618-001-prd-planning-wizard:atom-0103
- pldg-20260618-001-prd-planning-wizard:atom-0161
- pldg-20260618-001-prd-planning-wizard:atom-0166
- pldg-20260618-001-prd-planning-wizard:atom-0167
- pldg-20260618-001-prd-planning-wizard:atom-0168
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/02-prd-builder.md#SRC-PRD
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/03-planning-wizard.md#SRC-PLANNING
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/06-approve-build-plan-compile-worknodes.md#SRC-COMPILE
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/10-doc-and-contract-impact.md#SRC-IMPACT
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/09-bootstrap-prompts-and-transfer.md#SRC-PROMPTS
source_atom_ids:
- atom-0010
- atom-0011
- atom-0012
- atom-0023
- atom-0025
- atom-0032
- atom-0034
- atom-0035
- atom-0054
- atom-0103
- atom-0161
- atom-0166
- atom-0167
- atom-0168
decision_refs:
- dec-0004
- dec-0008
- dec-0009
- dec-0011
- dec-0029
- dec-0030
correction_refs:
- corr-0004
preserved_exact_tokens:
- after every substantive turn
- ledger_sync_blocked
- topic_id
- global planning state
- PRD ledger
- projection
- FR-001
- AC-001
- bounded slices
- source-addressable
- candidate requirement atoms
- controller
- conflict record
- source priority
- global records
- PlanUnit index
- acceptance-unit index
- lineage
- governance seal
- Deep Audit
- many bounded read-only subagents in parallel
- repair_closure_matrix.jsonl
- semantic closure registry
- repair_required
- finding_level
- ledger-to-Plans
- not runtime
negative_constraints:
- Do not defer ledger reconstruction until the end of the conversation.
- Do not advance a topic from chat state that has not been durably synchronized.
- Do not rely on one broad summary pass over huge source documents.
- Do not allow extraction subagents to independently author the final PRD.
- Do not silently average or erase contradictory requirements.
- Do not create disconnected authoritative ledgers per topic.
- Do not treat mutable planning-ledger projections as the sole Plan Compile authority.
- Do not treat repair_required=false warnings, previously_closed rows, or audit-artifact wording as repair work.
- Do not hand-edit generated shards, evidence, Spec Lock, or plan graph during the conversational ledger phase.
- Do not confuse the bootstrap compile Goal with the finished-product Approve And Build runtime.
owner_hints:
- Plans/PRD_Builder.md
- Plans/Planning_Ledger_System.md
- Plans/assistant-chat-design.md
- Plans/Planning_Wizard.md
- Plans/UI_Command_Catalog.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Plan_Document_System.md
- Plans/00-plans-index.md
- Plans/bootstrap/Codex_Prompts.md
- Plans/bootstrap/Bootstrap_Planning_Workflow.md
```

### PLS-015 - Native Ledger Service Runtime Contract

```yaml
plan_unit_id: PLS-015
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: 'The Native Ledger Service is the finished-product runtime owner for PRD Builder, Planning Wizard, topic, and compile-source ledger persistence. It provides strict append_event, upsert_record, update_projection, commit_turn, recover_turn, compact_ledger, and import_export APIs with ledger_id, PlanningRun/thread/topic binding, monotonic revision/CAS, idempotency keys, causation/correlation refs, source refs, and receipt hashes. A substantive PRD Builder or Planning Wizard turn is not durable until event append, record upserts, projection updates, handoff/currentness projection, and ledger_turn_commit receipt are atomically committed; failed partial writes leave the visible thread ledger_sync_blocked and disable topic advance, compile, approval, and downstream handoff until recovery proves append log, records, projections, and handoff state agree. Runtime certification must reject dangling, orphaned, cross-project, cross-snapshot, stale-revision, wrong-kind, or hash-mismatched *_ref and *_refs edges across PRD source records, PlanningRun records, ApprovedPlanPack, PlanApproved, PlanCompileRun, WorkGraph, WorkNodeRecord, activation, testing, and evidence receipts. Compaction and import/export preserve enough source-lineage, exact-token data, forwarding refs, and tombstone refs to reproduce canonical Plan evidence and revalidate every certified edge, while native storage implementation details may vary behind the service contract. The strict machine-readable contract lives in Plans/prd_planning_runtime_contracts.json and is validated by scripts/pm-prd-planning-runtime-validate.py through the standard plan gates.'
gui_related: false
gui_classification_reason: Runtime storage/API contract, not visual presentation.
depends_on: [PLS-014]
unblocks: [PRDB-004, PWIZ-002, PWIZ-004, PWIZ-012]
acceptance_criteria:
- Native ledger writes use atomic per-turn commit with revision/CAS and idempotency.
- ledger_sync_blocked clears only after append log, records, projections, and handoff/currentness state agree.
- Referential-integrity certification rejects stale, dangling, wrong-kind, wrong-project, wrong-revision, or hash-mismatched refs before terminal success.
- The runtime contract packet validates under python3 scripts/pm-plans-verify.py validate-prd-planning-runtime-contracts.
validation_surfaces:
- python3 scripts/pm-plans-verify.py validate-prd-planning-runtime-contracts
- python3 scripts/pm-plans-verify.py run-gates
risk_class: implementation_readiness
reasoning_tier: high
context_scope: native_ledger_service_contract
implementation_surfaces:
- Plans/Planning_Ledger_System.md
- Plans/prd_planning_runtime_contracts.json
- Plans/prd_planning_runtime_contracts.schema.json
- scripts/pm-prd-planning-runtime-validate.py
node_compile_hint:
  mode: native_runtime_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Planning_Ledger_System.md#PLS-014
- Plans/PRD_Builder.md#PRDB-004
- Plans/Planning_Wizard.md#PWIZ-002
- external_report:PRD_Planning_Runtime_Second_Sweep/IR-004
preserved_exact_tokens:
- Native Ledger Service
- append_event
- upsert_record
- update_projection
- commit_turn
- revision/CAS
- idempotency
- ledger_sync_blocked
- import/export
- referential integrity
negative_constraints:
- Do not treat the bootstrap file ledger as the finished native runtime service.
- Do not clear ledger_sync_blocked from chat memory or UI state alone.
- Do not certify runtime records whose IDs, hashes, record kinds, projects, revisions, or currentness disagree.
owner_hints:
- Plans/Planning_Ledger_System.md
- Plans/storage-plan.md
- Plans/prd_planning_runtime_contracts.json
```

## Ledger Compile Addendum - pldg-20260703-001-feature-intake

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260703-001-feature-intake` into this owner doc. The ledger remains source/planning memory; these PlanUnits are the live canonical evidence. This compile does not create WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or a governance seal.

### PLS-016 - P2-UPSTREAM-TRIAGE-CLOSURE-REGISTRY

```yaml
plan_unit_id: PLS-016
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: >-
  P2-UPSTREAM-TRIAGE-CLOSURE-REGISTRY (P2) is compiled as canonical Puppet Master intent for Tracking auto-closed/needs-repro/upstream issues without rediscovering them every pass: Imported external-repo finding extrepo-20260703-0087 / P2-UPSTREAM-TRIAGE-CLOSURE-REGISTRY (P2). The preserved PM gap/delta is: PM has a semantic closure registry for plan audits, but external-upstream watch findings need similar durable status/disposition to avoid repeated rediscovery. The observed external-repo signal remains source-lineage evidence: Pi issue #6280 was auto-closed/untriaged despite containing a real architectural request. | OpenCode issue/PR volume is very high and uses needs-compliance/repro style triage. | PM already discovered semantic closure registry needs internally.
gui_related: false
gui_classification_reason: Backend/orchestration contract; not itself GUI implementation work.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- ExternalRepoFinding records have finding_key, upstream_url, observed_state, PM disposition, reopen conditions, and freshness window.
- Auto-closed upstream issue is not treated as false merely because upstream closed it; PM can keep it as design evidence with status=upstream_auto_closed_pm_relevant.
- Repeated external audits reuse closed findings unless upstream content, PM coverage, or source family changed.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- ExternalRepoFinding records have finding_key, upstream_url, observed_state, PM disposition, reopen conditions, and freshness window.
- Auto-closed upstream issue is not treated as false merely because upstream closed it; PM can keep it as design evidence with status=upstream_auto_closed_pm_relevant.
- Repeated external audits reuse closed findings unless upstream content, PM coverage, or source family changed.
risk_class: p2_transport_websocket_streaming_coverage
reasoning_tier: standard
context_scope: transport_websocket_streaming
implementation_surfaces:
- Plans/Planning_Ledger_System.md
node_compile_hint:
  mode: p2_upstream_triage_closure_registry
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0091
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0091
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0087/P2-UPSTREAM-TRIAGE-CLOSURE-REGISTRY@line=87
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0087/P2-UPSTREAM-TRIAGE-CLOSURE-REGISTRY
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_final_external_repo_closure_backlog_2026-07-03.jsonl:14
source_atom_ids:
- atom-0091
external_atom_id: extrepo-20260703-0087
source_row_id: P2-UPSTREAM-TRIAGE-CLOSURE-REGISTRY
priority: P2
finding_family: Tracking auto-closed/needs-repro/upstream issues without rediscovering them every pass
target_docs:
- Planning_Ledger_System.md
- GitHub_Integration.md
- Research_Mode / audit prompts
- Contracts_V0.md
owner_hints:
- Planning_Ledger_System.md
- GitHub_Integration.md
- Research_Mode / audit prompts
- Contracts_V0.md
preserved_exact_tokens:
- extrepo-20260703-0087
- P2-UPSTREAM-TRIAGE-CLOSURE-REGISTRY
- P2
- Tracking auto-closed/needs-repro/upstream issues without rediscovering them every pass
negative_constraints: []
observed_signal: 'Pi issue #6280 was auto-closed/untriaged despite containing a real architectural request. | OpenCode issue/PR volume is very high and uses needs-compliance/repro style triage. | PM already discovered semantic closure registry needs internally.'
pm_gap_or_delta: PM has a semantic closure registry for plan audits, but external-upstream watch findings need similar durable status/disposition to avoid repeated rediscovery.
relationship_to_prior_reports: Meta-process addition rather than product runtime P0.
compile_disposition: create_new_planunit
```

## FABLE Residual Planning Ledger Service Cleanup Addendum - 2026-07-07

This addendum closes only residual FABLE Critical/High Planning Ledger rows for native service storage/API boundaries. It keeps the ledger as planning/source memory and does not write canonical Plans except through explicit compile phases.

### PLS-019 - Native Ledger Service Storage And API Boundary

```yaml
plan_unit_id: PLS-019
unit_type: schema_contract
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: >-
  Native Ledger Service is an in-process API boundary over the ledger storage plan, not an implied network daemon.
  Its canonical source memory is the seglog EventRecord stream (SP-339); the governed ledger directory is the
  bootstrap incarnation (PLS-002). Redb indexes, Markdown and exports are derived views. The service exposes append_event,
  commit_turn, recover_turn, snapshot_state, import_package, and export_package request/response shapes with monotonic
  revision and CAS (PLS-015), idempotency, source_ref, actor_ref, and validation receipt fields.
  Plans/prd_planning_runtime_contracts.json native_ledger_service defines the compact_ledger operation fields in its
  compact_ledger row and the package metadata fields for import_package and export_package in its import_export row.
  Deep Plan revisions retain older sessions as immutable history (PLS-020). Planning Wizard promotion never writes
  back into a sealed session (PLS-021), and a sealed source app ledger stays immutable (PLS-024).
  Field types of the request and response fields the acceptance criteria name: ledger_id is a non-empty string (only
  bootstrap ledgers use the pldg- id form of Plans/ledgers/v2/schemas/ledger_core.schema.json ledger_id); event_id,
  turn_id,
  last_committed_turn_id and recommended_replay_start_event_id are non-empty strings, the last two null when no turn
  has committed or nothing needs replay; idempotency_key is a non-empty string; event_type is one of the closed list
  ledger_opened, exchange_recorded, command_recorded, source_intake_recorded, compile_recorded, audit_recorded,
  recovery_recorded and bootstrap_event_imported; payload is the closed JSON object the Native Ledger Service record
  kinds table after this unit gives its event_type (each value is a planning-ledger record kind); source_ref is a nullable non-empty string; actor_ref is a
  non-empty string; parent_event_ids[], accepted_atom_ids[], rejected_atom_ids[] and unapplied_event_ids[] are arrays
  of unique non-empty strings; open_item_updates[] is an array of OpenItemUpdate objects and conflict_records[] an
  array of RecoveryConflict objects, both typed in the item tables after this unit; expected_projection_version,
  expected_current_version, committed_projection_version and projection_version are non-negative integers,
  expected_projection_version nullable when omitted; validation_receipt_ref is a non-empty string.
  Failure results, each a refusal that writes nothing. After scope and authorization checks, request validation runs
  first: append_event refuses with invalid_request an event_type outside the closed list or a payload
  that does not match its event_type's payload schema, and commit_turn refuses with invalid_request an
  open_item_updates[] item that is not an OpenItemUpdate object of the item table. Then append_event and
  commit_turn resolve an existing key and digest (append_event by idempotency_key, commit_turn by turn_id): the
  same key and digest returns the original event or result, and a different digest is idempotency_conflict; the digest
  is the SHA-256 of the request's canonical JSON (keys sorted, no insignificant whitespace, UTF-8) without its
  idempotency_key. Only a
  new write runs the version check, returning stale_revision when expected_projection_version (append_event, when set)
  or expected_current_version (commit_turn) differs from the current version, a new commit_turn refuses with
  invalid_request an open_item_updates[] item whose record_id is not upserted in the same turn at its record_revision,
  and a new append_event refuses with
  invalid_request a ledger_opened on a ledger that already has an event and any other event_type as the first record of
  a newly created native ledger (an imported bootstrap ledger starts with its bootstrap_event_imported events).
  A failed commit after partial writes leaves the prior committed revision visible and the thread ledger_sync_blocked
  (PLS-015), including an interruption after append and record upsert but before the ledger_turn_commit_receipt.
  Recovery reports last_committed_revision,
  repair_actions and ledger_sync_blocked_state as required by Plans/prd_planning_runtime_contracts.json
  native_ledger_service recover_turn. It repairs the turn without duplicating effects on retry and clears the block
  only once the append log, records, projections and handoff state agree on revision. A handoff at an older revision
  is handoff_stale even when its last_event_id matches the last committed event. While the thread is
  ledger_sync_blocked, append_event and commit_turn refuse
  every write except recover_turn's own repair with ledger_sync_blocked. For PRD Builder answer upsert, PRDB-024 maps
  the ledger_sync_blocked owner state to the degraded disabled reason under the common CV-333 response envelope.
  import_package returns import_path_traversal, import_absolute_path,
  import_symlink_escape, import_package_too_large, import_expanded_too_large, or import_ledger_collision (an id or
  name collision with no recorded replace or keep-both policy).
  Before publishing any imported projection, import_package validates hash_manifest and the target existence,
  kind, project, revision and hash of each reference. A valid manifest with a reference into the wrong project
  fails that check. Compaction preserves forwarding or tombstone refs for every certified edge
  (PLS-015 and Plans/prd_planning_runtime_contracts.json cross_record_referential_integrity).

  Open question (owner): PLS-015 and the PLS-019 runtime row require idempotent recovery effects and an auditable
  repair. Should the recovery key use ledger_id and turn_id or a dedicated key? Should an exact retry return the
  original result or a current recovery observation, and should it reuse the original receipt or record a separate
  audit observation?

  Open question (owner): PRDB-011 determines the resulting conflict states. What should OpenItemUpdate.change record
  when first detection resolves automatically and both opened and resolved apply, or when an explicit reopen resolves
  automatically and both reopened and resolved apply? When withdrawing a selected claim moves a standing resolution
  into a block without explicit reopen, should opened extend to entry into a block or should updated extend to that
  claim-driven change?
gui_related: false
gui_classification_reason: Ledger service storage and API boundaries are planning infrastructure contracts, not GUI presentation.
depends_on: [PLS-002, PLS-015]
unblocks: []
acceptance_criteria:
  - append_event requires ledger_id, event_id, idempotency_key, event_type, payload, source_ref?, actor_ref, parent_event_ids[], and expected_projection_version?.
  - commit_turn requires ledger_id, turn_id, accepted_atom_ids[], rejected_atom_ids[], open_item_updates[], expected_current_version, and emits committed_projection_version plus validation_receipt_ref.
  - recover_turn requires ledger_id and turn_id and returns last_committed_turn_id, unapplied_event_ids[], projection_version, conflict_records[], and recommended_replay_start_event_id. Recovery is idempotent and records repairs in a ledger_recovery_receipt (Plans/prd_planning_runtime_contracts.json native_ledger_service recover_turn).
  - Interrupt a turn after append and record upsert, before its ledger_turn_commit_receipt. Observe the prior committed revision with no partial visible advance, and observe last_committed_revision, repair_actions and ledger_sync_blocked_state through recover_turn. The block clears only at four-way revision agreement, and retrying recovery produces no duplicate effects (PLS-015 and Plans/prd_planning_runtime_contracts.json native_ledger_service).
  - With the append log, records and currentness projection at the committed revision, give the handoff the last committed event ID and an older revision. Recovery reports handoff_stale and requires rewrite_handoff before clearing ledger_sync_blocked, with no projection_stale finding for the currentness projection (PLS-015).
  - import_package rejects path traversal, absolute paths, symlink escape, package-size overflow, expanded-size overflow, and ledger id/name collision unless explicit replace or keep-both policy is recorded. It validates hash_manifest before imported state is visible (Plans/prd_planning_runtime_contracts.json native_ledger_service import_export). Bootstrap record import preserves record identity, source refs, decisions, questions, blockers, corrections, and gui_related classification (PLS-002).
  - import_package verifies target existence, kind, project, revision and hash before any imported projection is visible. A package with a valid hash_manifest and a wrong-project target is rejected before projection publication. After compaction every certified edge still has its forwarding or tombstone ref (PLS-015 and Plans/prd_planning_runtime_contracts.json cross_record_referential_integrity).
  - Storage bindings name the seglog EventRecord stream as the canonical source memory of the Native Ledger Service and mark redb/search/projection/export surfaces as rebuildable derived views. Amended 2026-10-31 (DL-270): per SP-339 the service keeps no always-on JSONL mirror or JSON state files; JSONL or JSON appear only as pm export output on request. JSONL/JSON files remain canonical only for the bootstrap ledger under Plans/ledgers/v2/.
  - append_event accepts only an event_type of the Native Ledger Service record kinds table with a payload that matches that type's closed payload schema, and refuses any other request with invalid_request before key resolution, writing nothing; ledger_opened is the first record of a newly created native ledger and is refused on a ledger that already has an event, while an imported bootstrap ledger starts with its bootstrap_event_imported events and import_package never synthesizes a ledger_opened (a new write that breaks this is refused with invalid_request after key resolution), and compact_ledger, export_package and import_package append no event of their own.
  - commit_turn refuses with invalid_request, writing nothing, a malformed open_item_updates[] item before key resolution and, on a new write after it, an item (item_kind, record_id, record_revision, change) whose record is not upserted in the same turn at that revision, so an exact replay returns its original result; recover_turn returns each disagreement it finds as a RecoveryConflict whose repair_action is the one its conflict_kind fixes, and the thread stays ledger_sync_blocked while any remains.
  - Exercise first detection and a later claim change that leaves the conflict blocked as separate updates. Also exercise an explicit reopen that resolves automatically and withdrawal of a selected claim that leaves equally ranked claims with different values. Each update identifies the upserted ConflictRecord at its new record_revision; the reopened record takes the automatic tie-break outcome and the withdrawal becomes blocked_requires_user_decision (PRDB-011).
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py lint-contractrefs
  - python3 scripts/pm-audit-closure.py validate --audit-dir Plans/.audits/fable-20260706 --require-closure-matrix --require-effective-status --source-artifact residual_feature_contract_findings.jsonl
risk_class: fable_residual_ledger_service_boundary_drift
reasoning_tier: high
context_scope: residual_feature_contract_cleanup
implementation_surfaces:
  - Plans/Planning_Ledger_System.md
node_compile_hint:
  mode: native_ledger_service_storage_api_boundary
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - fablereport.md:1190
  - fablereport.md:1191
  - fablereport.md:1192
  - Plans/.audits/fable-20260706/buildability_repair_registry.jsonl
source_atom_ids: []
preserved_exact_tokens:
  - "Native Ledger Service"
  - "storage-backed"
  - "append_event"
  - "commit_turn"
  - "recover_turn"
  - "import"
  - "export"
negative_constraints:
  - Do not turn ledger source memory into canonical product prose without an explicit compile request.
  - Do not imply a network service, runtime dispatch, WorkNode creation, NodeSeed creation, executable queue, implementation file, or production build task.
owner_hints:
  - Plans/Planning_Ledger_System.md
  - Plans/storage-plan.md
```

Native Ledger Service record kinds (PLS-019). These are planning-ledger record kinds, not Event Authority event families. Emitting any of them as a product event requires an Event Authority registration request. An append's `event_type` field carries one of them. A turn appends the event or events whose rows below describe what it committed (one per kind of action, so `commit_turn` carries plural `append_receipts`). Every payload is a closed object: the fields listed are all of its fields and each is required. The thread and topic binding travels in the event envelope (`Plans/prd_planning_runtime_contracts.json` `native_ledger_service` `append_event`: `thread_id`, `topic_id_or_null`), not in the payload, and a record upsert cites the events it comes from in `source_event_ids` (`upsert_record`). `compact_ledger`, `export_package` and `import_package` append no event of their own: their receipts (`ledger_compaction_receipt`, `ledger_import_export_receipt`) record them, an imported native package's events keep their `event_id` and `event_type`, and a bootstrap ledger's events arrive as `bootstrap_event_imported`.

| `event_type` | Appended when | Payload fields and types |
| --- | --- | --- |
| `ledger_opened` | A native ledger is created; it is the first record of a newly created ledger and is never appended to a ledger that already has an event, so a ledger imported from a bootstrap ledger has none (PLS-002, PLS-009, PLS-015, and PLS-020 for a Deep Plan session). | `ledger_profile`: enum `prd_builder`, `planning_run`, `compile_source` or `assistant_deep_plan` (topics are `topic_id`-scoped records inside their Planning Run ledger, PLS-014); `owner_ref`: non-empty string, the PRD Builder workspace, PlanningRun, compile source or DeepPlanLedgerSession the ledger backs; `summary`: non-empty string. |
| `exchange_recorded` | A substantive PRD Builder, Planning Wizard or Deep Plan conversation exchange (PLS-006, PLS-014). | `turn_id`: non-empty string, the turn its `commit_turn` commits; `message_refs`: array of at least one unique non-empty string, the exchange's user and assistant messages; `summary`: non-empty string. |
| `command_recorded` | A user command, other than `cmd.prd_builder.source.import` (which records `source_intake_recorded`), whose committed effects write the ledger, such as `cmd.prd_builder.answer.upsert` (receipt effect `append_event`), the PRD Builder annotation, conflict, reopen and revision commands, and Planning Wizard topic operations and amendments. | `turn_id`: non-empty string; `command_id`: non-empty string, the canonical catalog id (a compatibility alias is recorded as the canonical id it projects to); `dispatch_id`: non-empty string, the `dispatch_id` of the command's response (`Plans/ui_command_response.schema.json`); `summary`: non-empty string. |
| `source_intake_recorded` | PRD Builder source intake, projection, extraction or controller reduction results are recorded (PLS-014; the `source_manifest`, `source_projection`, `extraction_result` and `reduction_receipt` records of `Plans/prd_planning_runtime_contracts.json`). | `turn_id`: non-empty string; `source_ids`: array of at least one unique non-empty string; `receipt_refs`: array of at least one unique non-empty string, the intake, projection, extraction and reduction receipts recorded; `summary`: non-empty string. |
| `compile_recorded` | A ledger-to-Plans compile phase or a topic compile writes its targets (PLS-011, PLS-014; the `topic_plan_draft` record). | `turn_id`: non-empty string; `compiled_atom_ids`: array of at least one unique non-empty string; `target_refs`: array of at least one unique non-empty string, the Plans documents, PlanUnits or topic plan drafts written; `summary`: non-empty string. |
| `audit_recorded` | An audit, repair or closure cycle is recorded (PLS-012, PLS-014; the `topic_audit_cycle` record). | `turn_id`: non-empty string; `audit_id`: non-empty string; `finding_refs`: array of unique non-empty strings; `closure_refs`: array of unique non-empty strings; `summary`: non-empty string. |
| `recovery_recorded` | `recover_turn` repairs records, projections or handoff state; the repair's record upserts cite it in `source_event_ids` (PLS-015). | `recovered_turn_id`: non-empty string, the turn being recovered; `repaired_conflict_ids`: array of at least one unique non-empty string, the `conflict_id` values of the RecoveryConflict items the repair resolves; `summary`: non-empty string. |
| `bootstrap_event_imported` | `import_package` brings in an event of a bootstrap ledger, which keeps its `event_id` (PLS-002). | `bootstrap_ledger_id`: string in the `pldg-` id form of `Plans/ledgers/v2/schemas/ledger_core.schema.json` `ledger_id`; `bootstrap_event_type`: non-empty string, the event row's original `event_type`, or, for a row of the bootstrap ledger's event log that has none, its `record_type`; the bootstrap ledger's record rows are imported as records, not as events; `bootstrap_record`: JSON object, the original event-log record unchanged; `summary`: non-empty string, the record's `summary`, or `bootstrap_event_type` when it has none. |

OpenItemUpdate, the item of `commit_turn` `open_item_updates[]`. Every field is required; the item names an open-item record that the same turn upserts.

| Field | Type | Meaning |
| --- | --- | --- |
| `item_kind` | enum `question`, `blocker` or `conflict` | Question and blocker records (PLS-006, PLS-009) and PRD conflict records (PRDB-007, PRDB-011). |
| `record_id` | non-empty string | The open item's record identity. For `item_kind: conflict`, this is the ConflictRecord's `conflict_id` (PRDB-011). |
| `record_revision` | non-negative integer | That record's revision after this turn's upsert (`Plans/prd_planning_runtime_contracts.json` `native_ledger_service` `upsert_record` uses CAS for `revision`). |
| `change` | enum `opened`, `updated`, `deferred`, `resolved` or `reopened` | What the turn did to the open item: `deferred` only for a question the turn defers; for a conflict, `opened` covers first recording and also a later upsert that leaves an already blocked conflict in `blocked_requires_user_decision`. `resolved` describes entry into a `resolved_by_*` state, `reopened` describes a reopen that reruns its tie-break, and `updated` describes a claim change under a standing resolution. |

PRDB-011 defines the ConflictRecord state separately from the open-item change. An explicit reopen can rerun the tie-break and produce an automatic resolution on the same record upsert. Withdrawal of a selected claim can rerun the tie-break without an explicit reopen. If equally ranked remaining claims disagree, the new record revision is blocked and no standing user resolution survives.

RecoveryConflict, the item of `recover_turn` `conflict_records[]`: one disagreement among the append log, records, projections and handoff state, which must all agree before `ledger_sync_blocked` clears (PLS-015). Every field is required, and each `conflict_kind` fixes its `repair_action` and which comparison fields are null.

| Field | Type | Meaning |
| --- | --- | --- |
| `conflict_id` | non-empty string, unique within the response | The conflict. |
| `conflict_kind` | enum `unapplied_event`, `record_revision_mismatch`, `projection_stale`, `handoff_stale` or `orphan_write` | `unapplied_event`: an event appended by a turn that never committed. `record_revision_mismatch`: a record's revision differs from the one the last commit receipt naming it records. `projection_stale`: a projection is absent, or its revision or hash differs from what its source records produce. `handoff_stale`: the handoff state's `last_event_id` is absent or differs from the last committed event ID, or the handoff state's revision disagrees with the committed revision (PLS-015). A stale currentness projection is a `projection_stale`. `orphan_write`: a record or projection write, outside the turn of an `unapplied_event`, that no committed turn's receipt, and no import or compaction receipt (`ledger_import_export_receipt`, whose package `hash_manifest` lists every record and projection it imported, or `ledger_compaction_receipt`), names. |
| `subject_kind` | enum `event`, `record`, `projection` or `handoff` | `event` for `unapplied_event`; `record` for `record_revision_mismatch`; `projection` for `projection_stale`; `handoff` for `handoff_stale`; `record` or `projection` for `orphan_write`. |
| `subject_id` | non-empty string | The event, record, projection or handoff id. |
| `expected_revision`, `observed_revision` | non-negative integer, or null | Non-null for `record_revision_mismatch` and `projection_stale`, except that `observed_revision` is null for a `projection_stale` whose projection is absent; null for `unapplied_event`, `handoff_stale` and `orphan_write`. |
| `expected_hash`, `observed_hash` | 64-character lowercase hexadecimal SHA-256, or null | Non-null for `projection_stale`, except that `observed_hash` is null when the projection is absent; null for the other kinds. |
| `repair_action` | enum `replay_from_event`, `rebuild_projection`, `rewrite_handoff` or `discard_orphan_write` | `replay_from_event` for `unapplied_event` and `record_revision_mismatch`, starting at `recommended_replay_start_event_id`; `rebuild_projection` for `projection_stale`; `rewrite_handoff` for `handoff_stale`; `discard_orphan_write` for `orphan_write`. A repair acts on every event and write of the turn it repairs, so `replay_from_event` and `discard_orphan_write` never apply to the same turn. |

### PLS-017 - P2-AI-TRIAGE-CLOSURE-CONFIDENCE

```yaml
plan_unit_id: PLS-017
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: >-
  P2-AI-TRIAGE-CLOSURE-CONFIDENCE (P2) is compiled as canonical Puppet Master intent for AI triage closure confidence and reopen policy: Imported external-repo finding extrepo-20260703-0099 / P2-AI-TRIAGE-CLOSURE-CONFIDENCE (P2). The preserved PM gap/delta is: Semantic closure registry should extend to external issue triage with confidence, actor, evidence quality, and reopen triggers. The observed external-repo signal remains source-lineage evidence: Auto-closed/untriaged issue surfaces can bury real UI/input bugs while recurring warnings create noise.
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- Closed issue with new repro reopens by key
- Bot closure reason is user-visible
- Previously closed unchanged finding is suppressed with evidence
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Closed issue with new repro reopens by key
- Bot closure reason is user-visible
- Previously closed unchanged finding is suppressed with evidence
risk_class: p2_external_handoff_and_triage_coverage
reasoning_tier: standard
context_scope: external_handoff_and_triage
implementation_surfaces:
- Plans/Planning_Ledger_System.md
node_compile_hint:
  mode: p2_ai_triage_closure_confidence
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0103
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0103
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0099/P2-AI-TRIAGE-CLOSURE-CONFIDENCE@line=99
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0099/P2-AI-TRIAGE-CLOSURE-CONFIDENCE
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_one_more_external_repo_backlog_2026-07-03.jsonl:12
source_atom_ids:
- atom-0103
external_atom_id: extrepo-20260703-0099
source_row_id: P2-AI-TRIAGE-CLOSURE-CONFIDENCE
priority: P2
finding_family: AI triage closure confidence and reopen policy
source_repos:
- Pi
- Ghostty
- Cline
preserved_exact_tokens:
- extrepo-20260703-0099
- P2-AI-TRIAGE-CLOSURE-CONFIDENCE
- P2
- AI triage closure confidence and reopen policy
- Pi
- Ghostty
- Cline
negative_constraints: []
observed_signal: Auto-closed/untriaged issue surfaces can bury real UI/input bugs while recurring warnings create noise.
pm_gap_or_delta: Semantic closure registry should extend to external issue triage with confidence, actor, evidence quality, and reopen triggers.
compile_disposition: create_new_planunit
```

### PLS-018 - external_issue_closure

```yaml
plan_unit_id: PLS-018
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: >-
  external_issue_closure (P1) is compiled as canonical Puppet Master intent for external_issue_closure: Add ExternalIssueClosureRegistry The preserved PM gap/delta is: External issue/PR closure governance not clearly extended The observed external-repo signal remains source-lineage evidence: OpenCode needs:compliance auto-close user frustration
gui_related: false
gui_classification_reason: Backend/orchestration contract; not itself GUI implementation work.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- No auto-close without evidence/triage schema
- reopen conditions
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- No auto-close without evidence/triage schema
- reopen conditions
risk_class: p1_external_handoff_and_triage_hardening
reasoning_tier: standard
context_scope: external_handoff_and_triage
implementation_surfaces:
- Plans/Planning_Ledger_System.md
node_compile_hint:
  mode: external_issue_closure
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0116
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0116
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0112/external_issue_closure@line=112
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0112/external_issue_closure
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/opencode_pm_plan_change_matrix.csv:14
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md:3448-3472
source_atom_ids:
- atom-0116
external_atom_id: extrepo-20260703-0112
source_row_id: external_issue_closure
priority: P1
finding_family: external_issue_closure
target_docs:
- Plans/Planning_Ledger_System.md
- Plans/Prompt_Packet_Update_Process_Defect_Repair equivalent
- audit closure docs
owner_hints:
- Plans/Planning_Ledger_System.md
- Plans/Prompt_Packet_Update_Process_Defect_Repair equivalent
- audit closure docs
preserved_exact_tokens:
- extrepo-20260703-0112
- external_issue_closure
- P1
negative_constraints: []
observed_signal: OpenCode needs:compliance auto-close user frustration
pm_current_coverage: Semantic closure registry exists for audits
pm_gap_or_delta: External issue/PR closure governance not clearly extended
proposal_or_recommendation: Add ExternalIssueClosureRegistry
compile_disposition: create_new_planunit
```

## 4. Assistant Deep Plan Ledger Profile

This document gains one additional ledger profile: the Assistant Deep Plan profile. It is a third incarnation alongside the Bootstrap Planning Ledger and the Native Ledger Service, and it exists only to back the Deep Plan strategies (`Thorough`, `Exhaustive`, `BrainStorm`) owned by `Plans/Assistant_Plan_Runtime.md`. The Deep Plan profile uses the standard ledger record shapes defined by this owner; it does not fork them, and it does not become a second ledger owner living inside the Assistant.

The profile is run-scoped. One `DeepPlanLedgerSession` binds exactly one `assistant_plan_id` plus one `plan_version`, carries `status` in `collecting|ready|sealed|cancelled`, and holds refs for design atoms, decisions, questions, corrections, research, current state, and a `source_hash`. Records inside the session use the standard `design_atom`, decision, question, correction, and research record semantics defined in Section 1 and Section 2 of this document, so a Deep Plan ledger can be read, audited, and later promoted with the same tooling. A Plan revision creates a new session identity bound to the new version; older sessions remain immutable history. Session state lives in the runtime storage bound to the Assistant thread, not in `Plans/ledgers/v2/`, unless the ledger owner explicitly admits a compatible projection.

The Assistant Deep Plan profile explicitly does not run the bootstrap migration pipeline. It does not perform bootstrap ledger transfer, does not shard, does not write or refresh `Plans/_shards/**`, does not write global product canon into `Plans/**`, does not touch `Plans/.plan_index/**`, `Plans/.evidence/**`, or `Plans/Spec_Lock.json`, and does not emit governance seals or readiness receipts. `Plans/Bootstrap_Planning_Migration.md` remains the sole owner of that pipeline and is not invoked by any Assistant Plan strategy. A Deep Plan session is planning memory for one thread task; it is never repository specification memory.

The profile is also not available to a regular Assistant Plan. `Plan Quick`, `Plan Standard`, and `Plan Thorough` use the direct backend and create no ledger session at all. A request to open a ledger session for a regular Plan is rejected as an owner-boundary violation rather than silently upgraded, and a regular Plan that grows in scope becomes a Deep Plan only through an explicit user strategy choice.

Conversion is the profile's terminal step inside the Assistant. When the session reaches `ready`, the ledger compiles into one standardized human-readable Assistant Plan document revision under `Plans/Assistant_Plan_Runtime.md`. That conversion produces a Plan document only; it does not by itself create PlanUnits. Scoped PlanUnit materialization happens later, on Build approval, under the scoped profile owned by `Plans/Plan_Document_System.md`, and remains outside this document's authority.

Promotion is the profile's only route out of the Assistant. `Send To Planning Wizard` may carry the sealed session ref, its question/decision/correction/research records, source and answer identity, and the `source_hash` into `Plans/Planning_Wizard.md`, which then owns its own PlanningRun ledger work under its own rules. Promotion preserves lineage; it does not transfer ledger ownership, and Planning Wizard never writes back into a sealed Deep Plan session.

Question records in a Deep Plan session are the shared question registry for the whole run. When `BrainStorm` or `Grill Me` is active, question requesters and the participant interviewing the user share the same registry through its host; the Wonderer neither asks the user nor reads or writes its counter (DL-218), so the strategy's base maximum of user-decision questions (Plan 3/6/8, Deep Plan 10/15/20), the configured Grill extension (default `+25`), duplicate merging, imported prior thread answers, and researched-instead-of-asked dispositions are counted once across all participants rather than per agent. `Plans/Collaborative_Workflows.md` owns participant protocol and `Plans/Skills_System.md` owns the Wonderer and Grill Me methodology; this document owns only the durable question record shape and its single-registry guarantee.

ContractRef: ContractName:Plans/Assistant_Plan_Runtime.md, ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Planning_Wizard.md, ContractName:Plans/Collaborative_Workflows.md, ContractName:Plans/Bootstrap_Planning_Migration.md

### PLS-020 - Assistant Deep Plan Run-Scoped Ledger Profile

```yaml
plan_unit_id: PLS-020
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: >-
  Planning Ledger System owns an Assistant Deep Plan profile that provides a run-scoped native ledger for
  Deep Plan Thorough, Exhaustive, and BrainStorm only. One DeepPlanLedgerSession binds exactly one
  assistant_plan_id and plan_version, carries status collecting, ready, sealed, or cancelled, and holds
  design-atom, decision, question, correction, research, current-state, and source_hash refs using the
  standard ledger record shapes. The profile does not run the bootstrap migration or transfer pipeline,
  does not shard, does not modify Plans product canon, generated indexes, evidence, or Spec Lock, and is
  not available to regular Plan Quick, Standard, or Thorough, which create no ledger at all. PLS-024 adds
  actual application Server/thread/Computer ownership and immutable N25 lineage; it does not add a product
  bootstrap ledger or broaden regular Plan eligibility.
gui_related: false
gui_classification_reason: Ledger session shape, scope, and pipeline exclusion are backend planning-memory semantics; the Assistant surfaces only a read-only plan-process projection owned elsewhere.
depends_on:
  - PLS-001
  - PLS-002
  - PLS-015
unblocks: []
acceptance_criteria:
  - A Deep Plan session validates against the standard ledger record shapes and binds exactly one plan identity and version.
  - Opening a ledger session for a regular Plan strategy is rejected as an owner-boundary violation and is never silently upgraded.
  - No Deep Plan session run writes Plans/_shards, Plans/.plan_index, Plans/.evidence, Plans/Spec_Lock.json, or product canon.
  - A Plan revision creates a new session identity and leaves prior sessions immutable.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-bootstrap-ledger-validate.py
risk_class: assistant_ledger_pipeline_bleed
reasoning_tier: high
context_scope: assistant_deep_plan_ledger_profile
implementation_surfaces:
  - Plans/Planning_Ledger_System.md
  - Plans/Assistant_Plan_Runtime.md
node_compile_hint:
  mode: ledger_profile_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:DPLAN-002"
  - "pm-assistant-implementation-2026-09-02-recovered:DPLAN-003"
  - "pm-assistant-implementation-2026-09-02-recovered:PLAN-008"
  - "packet:02_RUNTIME_AND_STORAGE_CONTRACTS.md#5.4"
  - "packet:01_IMPLEMENTATION_SPEC.md#5.4"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "DeepPlanLedgerSession"
  - "pm.assistant_plan.deep_ledger_session.v1"
  - "collecting|ready|sealed|cancelled"
negative_constraints:
  - Do not run the bootstrap ledger transfer or migration pipeline for an Assistant Plan.
  - Do not shard, seal, or index a Deep Plan session as product canon.
  - Do not create a ledger session for a regular Plan strategy.
owner_hints:
  - Plans/Planning_Ledger_System.md
  - Plans/Assistant_Plan_Runtime.md
```

### PLS-021 - Deep Plan Conversion, Promotion, And Shared Question Registry

```yaml
plan_unit_id: PLS-021
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: >-
  A ready Deep Plan ledger session compiles into exactly one standardized Assistant Plan document revision
  and creates no PlanUnits by that act; scoped PlanUnit materialization happens later on Build approval
  under the Plan Document System scoped profile. Send To Planning Wizard is the only promotion route out
  of the Assistant and carries the sealed session ref, question, decision, correction, and research
  records, source and answer identity, and source_hash into Planning Wizard, which then owns its own run
  ledger and never writes back into a sealed session. Question records in a session form one shared
  registry across every participant so the strategy's question base (Plan 3/6/8, Deep Plan 10/15/20), the
  configurable Grill extension defaulting to plus twenty-five, duplicate merging, imported thread answers,
  and researched dispositions are counted once for the whole run rather than per agent. An app Deep Plan
  conversion/handoff uses PLS-024 and exact source/version/hash lineage through APR-074. Scope movement
  does not reinterpret a sealed session or run the development bootstrap compile workflow.
gui_related: false
gui_classification_reason: Conversion, promotion payload, and registry counting are backend record semantics; the visible questionnaire and Plan card are owned by other documents.
depends_on:
  - PLS-020
  - PLS-008
unblocks: []
acceptance_criteria:
  - Ledger conversion yields one Plan document revision and zero PlanUnits.
  - A promotion payload preserves session ref, records, source and answer identity, and source_hash, and Planning Wizard cannot mutate the sealed session.
  - Enabling Grill Me mid-run raises the effective maximum without resetting the count already consumed.
  - Two participants asking the same semantic question consume one registry entry.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-bootstrap-ledger-validate.py
risk_class: deep_plan_conversion_or_question_registry_drift
reasoning_tier: high
context_scope: deep_plan_conversion_and_questions
implementation_surfaces:
  - Plans/Planning_Ledger_System.md
  - Plans/Planning_Wizard.md
  - Plans/Collaborative_Workflows.md
node_compile_hint:
  mode: ledger_conversion_and_registry_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:DPLAN-003"
  - "pm-assistant-implementation-2026-09-02-recovered:DPLAN-008"
  - "pm-assistant-implementation-2026-09-02-recovered:BRAIN-003"
  - "pm-assistant-implementation-2026-09-02-recovered:BRAIN-004"
  - "pm-assistant-implementation-2026-09-02-recovered:BRAIN-005"
  - "packet:15_EDGE_CASE_CLOSURES.md#4"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "Send To Planning Wizard"
  - "Grill Me"
  - "source_hash"
negative_constraints:
  - Do not create PlanUnits at ledger conversion time.
  - Do not reset the question count when Grill Me is enabled mid-run.
  - Do not let Planning Wizard write back into a sealed Deep Plan session.
owner_hints:
  - Plans/Planning_Ledger_System.md
  - Plans/Assistant_Plan_Runtime.md
  - Plans/Planning_Wizard.md
```

## Additive Correction v4 — One Question Registry Per Run (2026-09-03)

`QMAX-005..008`, `QMAX-016`. This owner keeps the durable question record shape and its
single-registry guarantee; the arithmetic and the admission decision are owned by
`Plans/Assistant_Plan_Runtime.md` (`QMAX-001..016`).

- The registry is keyed by the **planning run**, not by participant, agent, pass, or card. Every
  BrainStorm question requester and the participant running Grill Me (a switch, not a participant
  of its own) share the same registry through its host. The Wonderer never asks the user or
  reads or writes its counter (DL-218), and the ceiling is never multiplied by participant count.
- A `QuestionItem` is charged once, when its stable identity is first durably presented to the
  user. Re-render, reconnect, restart, retry, and panel reopen resolve the existing record rather
  than writing a new one.
- Plan revisions continue the same registry; only a genuinely new Plan identity starts a new one.
  Plan version is never the registry key.
- The registry records duplicate merges, imported prior-thread answers, and
  researched-instead-of-asked dispositions, which is what makes `reused_answer_count` and
  `research_resolved_count` reconstructible after a restart.

## Working Notebook Boundary Addendum (2026-09-05)

Packet `PM-WNC-2026-09-05-v1`. The Working Notebook (`Plans/Working_Notebook.md`) is casual/working-state memory and is distinct from planning ledgers: notebook text never becomes ledger source, canonical Plans prose, or a substitute for design atoms. Mandatory ledger turn writes remain mandatory at their owned boundaries regardless of notebook capture settings; PRD Builder, Planning Wizard, and Deep Plan workflows continue to record accepted requirements, corrections, and decisions in their canonical ledger records, with notebook content at most an explicit capture source referenced by lineage. Notebook content never becomes the sole requirement source, and future WorkNode/audit integration for notebooks is specified as readiness metadata only (no nodes are created by this packet).

```yaml
plan_unit_id: PLS-022
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: Working Notebook content is distinct from ledger source memory and canonical Plans prose. Mandatory ledger turn writes remain mandatory at owned boundaries regardless of notebook settings; accepted requirements and corrections are captured in their canonical planning owners with notebook text at most an explicitly referenced capture source. Notebook content never becomes the sole requirement source, and no WorkNodes or NodeSeeds are created for notebooks.
gui_related: false
gui_classification_reason: Ledger boundaries are planning-governance behavior, not GUI work.
depends_on: [PLS-001, WN-011]
unblocks: []
acceptance_criteria:
  - Disabling notebook capture never disables ledger turn writes.
  - Requirements and corrections live in canonical planning owners, not only in notes.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: source_authority_drift
reasoning_tier: high
context_scope: planning_ledger
implementation_surfaces: [Plans/Planning_Ledger_System.md, Plans/Working_Notebook.md, Plans/PRD_Builder.md, Plans/Planning_Wizard.md]
node_compile_hint: {mode: governance_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_packet:PM-WNC-2026-09-05-v1:WNC-I05
  - source_packet:PM-WNC-2026-09-05-v1:WNC-A41
preserved_exact_tokens: ["mandatory ledger turn writes", "design atoms", "not a substitute"]
negative_constraints:
  - Do not treat notebook text as ledger source or canonical Plans prose.
  - Do not relax ledger write obligations because notebook capture exists.
owner_hints: [Plans/Planning_Ledger_System.md, Plans/Working_Notebook.md]
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/Working_Notebook.md

## External Research Landing Boundary Addendum (2026-09-17)

Every external research wave that changes canon lands through a ledger registered here (`Plans/External_Research.md`, `ERS-006`). The ledger is the landing record, not the research result: it carries the corrections as correction records with the finding ids they repair, the design atoms and decisions that compiled them, the questions the wave raised with their answers and answer bases, and the compile queue that names the owner PlanUnits produced. Research artifacts, adjudication bundles and run manifests stay where they were published and are cited by path and SHA-256; they are never copied into the ledger as canon. A ledger is not the authorization: a correction lands under the standing repair authorization after its currentness re-check and independent review, and a capability or product choice lands only after the user's recorded answer.

### PLS-023 - External Research Landing Boundary

```yaml
plan_unit_id: PLS-023
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: An external research wave that changes canon is landed through a registered v2 ledger carrying its corrections, design atoms, decisions, questions with their answer bases, and the compile queue naming the owner PlanUnits produced. Research bundles and run manifests remain published where they were produced and are cited by path and SHA-256 rather than copied into the ledger. The ledger records the landing; it does not authorize it, because a correction lands under the standing repair authorization only after its currentness re-check and independent review, and a capability or product choice lands only after the user's recorded answer.
gui_related: false
gui_classification_reason: Ledger landing boundaries are planning-governance behavior, not GUI work.
split_recommended: false
depends_on: [PLS-001, ERS-006]
unblocks: []
acceptance_criteria:
  - A research landing has a registered ledger whose correction records name the finding ids they repair.
  - Every cited research artifact appears by path and SHA-256 and is not copied into the ledger as canon.
  - The ledger records, and never substitutes for, the currentness re-check, the independent review and the user's answer.
  - Open questions the wave raised are ledger question records, not placeholders left in canon text.
validation_surfaces:
  - python3 scripts/pm-bootstrap-ledger-validate.py
  - python3 scripts/pm-plan-index.py validate
risk_class: source_authority_drift
reasoning_tier: high
context_scope: planning_ledger
implementation_surfaces: [Plans/Planning_Ledger_System.md, Plans/External_Research.md, Plans/ledgers/v2/ledger_registry.json]
node_compile_hint: {mode: governance_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/External_Research.md:ERS-006
  - reports/jujutsu-research-2026-09-11/continuation3-landing/README.md
preserved_exact_tokens: ["standing repair authorization", "currentness", "independent review", "ledger question record"]
negative_constraints:
  - Do not treat a ledger record as the authorization for a canon change.
  - Do not copy a research bundle into the ledger as canonical prose.
  - Do not leave a research wave's open question as a placeholder in canon instead of a ledger question record.
owner_hints: [Plans/Planning_Ledger_System.md, Plans/External_Research.md]
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/External_Research.md

### PLS-024 - Application Deep Plan Ledger Custody And Lineage

```yaml
plan_unit_id: PLS-024
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: The Assistant Deep Plan profile admits a DeepPlanLedgerSession in application scope with project_id=null,
  actual Server/thread/Computer, exact assistant_plan_id/plan_version and source_hash. It reuses the existing design-atom/decision/question/correction/research/current-state
  registry, statuses and question counter; regular Plan opens no ledger. Scope belongs to the session's execution/custody
  wrapper and is not a Project sentinel. App canonical records use the same bounded retention/holds/backup owners.
  A source app ledger stays immutable when sealed; N25 carries an explicit linked destination session/source map
  or a separately owner-admitted binding and never reinterprets accepted source bytes. Runtime Deep Plan does not
  run the PM bootstrap transfer pipeline or write product Plans/**, owner docs, shards, .plan_index, .evidence or
  Spec_Lock.json. Scoped ledger/bundle details remain secondary to the readable Assistant Plan.
gui_related: false
gui_classification_reason: Defines identity, custody, admission or compiler boundaries; visual placement is consumed
  from GUI owners.
depends_on:
- PLS-020
- AI-069
unblocks: []
acceptance_criteria:
- App Deep Plan session keeps exact Plan/version/source and shared question state through restart/export/backup.
- Regular Plan creates no ledger; conversion preserves sealed source and exact destination lineage.
- No runtime operation writes product canon or governance.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-assistant-contract-check.py
- scripts/pm-plan-index.py
risk_class: scope_authority_and_custody
reasoning_tier: high
context_scope: application_and_project_workflows
implementation_surfaces:
- Plans/Planning_Ledger_System.md
node_compile_hint:
  mode: contract_specification
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#N21-N22; Plan-Deep-Plan
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c
- 'Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It''s only planning wizard/prd
  builder/orchestrator that isn''t.'
preserved_exact_tokens:
- DeepPlanLedgerSession
- project_id=null
- assistant_plan_id/plan_version
- source_hash
- N25
- Plans/**
- .plan_index
- .evidence
- Spec_Lock.json
negative_constraints:
- No bootstrap-ledger reuse, Project sentinel, duplicated question counter or canonical-product authority.
owner_hints:
- Plans/Planning_Ledger_System.md
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md#PLS-024, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md

## Closure Re-Audit And Anchor-Scoped Evidence Addendum (2026-11-04)

Jared's answer of 2026-11-04 to the governance-residuals question on audit closure ("B then add C") makes closure re-audits and anchor-scoped evidence hashes owner canon. PLS-012 keeps the registry contract; this unit adds how a closure whose evidence changed is re-audited and recorded without rewriting history.

### PLS-025 - Closure Re-Audit Records And Anchor-Scoped Evidence Hashes

```yaml
plan_unit_id: PLS-025
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: The global semantic closure registry stays append-only. No row is rewritten, restamped or deleted,
  and no refreshed evidence hash is written without the re-audit that justifies it. A closure whose evidence changed
  is re-audited against the current Plans text and recorded by appending one row that keeps its finding_key, names
  the row it supersedes by closure_id, line and the SHA-256 of that row's exact JSONL line, and binds a per-row
  re-audit record by path and canonical SHA-256. The record carries the claim, the dependency anchors, verbatim
  evidence quotes and the verdicts of the recheck worker and two blind reviewers, and all three verdicts agree.
  supported keeps the closure_status; resolved_differently records the closed status that now fits;
  superseded_by_later_closure defers to a later closure of the same finding; not_supported appends a reopened row
  that stays open until a later re-audit closes it. Re-audit rows use hash_scope anchor.v1, whose owner and closure
  evidence hashes cover only the PlanUnit, Markdown section, JSON pointer, JSONL row or Python definition the closure
  depends on, so an edit elsewhere in the same file does not stale it. Derived Plans/.plan_index, Plans/_shards and
  Plans/.evidence files and line numbers are never anchors; a whole file is hashed only for immutable audit artifacts
  under Plans/.audits. Rows without hash_scope keep whole-file hashes for every ref. A stale row stops failing
  validation only when a valid re-audit row supersedes it.
gui_related: false
gui_classification_reason: Governs audit-closure records and validator semantics; no GUI surface.
depends_on:
- PLS-012
- PDS-014
unblocks: []
acceptance_criteria:
- python3 scripts/pm-audit-closure.py self-test passes, covering edited, reused, duplicated and finding-key-mismatched
  supersession, missing or disagreeing reviewers, quotes outside the anchored text, derived and whole-file anchors,
  edits inside and outside an anchor, reopen and re-close, and an idempotent reaudit-append that holds back records
  whose anchors moved since the recheck.
- Rows without hash_scope validate exactly as before.
- validate-audit-closure counts a reopened row as open until a valid re-audit row supersedes it.
validation_surfaces:
- python3 scripts/pm-audit-closure.py self-test
- python3 scripts/pm-audit-closure.py validate
- python3 scripts/pm-plans-verify.py validate-audit-closure
risk_class: governance_integrity
reasoning_tier: high
context_scope: semantic_audit_closure
implementation_surfaces:
- scripts/pm-audit-closure.py
- scripts/pm-plans-verify.py
- Plans/.audits/_semantic_closure_registry.jsonl
node_compile_hint:
  mode: contract_specification
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- 'Jared, 2026-11-04, answering question 3 of share/puppet-master/2026-11-04-governance-residuals/REPORT.md: "B then
  add C"'
- Plans/Decision_Log.md#DL-039
preserved_exact_tokens:
- hash_scope
- anchor.v1
- supersedes
- reaudit
- reaudit-append
- resolved_differently
- superseded_by_later_closure
- not_supported
negative_constraints:
- No restamping or rewriting of closure-registry rows or hashes (DL-039).
- No supersession without a hash-bound re-audit record whose three verdicts agree.
- No latest-row-per-finding shortcut; a reopened row stays open until a re-audit row validly supersedes it.
owner_hints:
- Plans/Planning_Ledger_System.md
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md#PLS-025, ContractName:Plans/Planning_Ledger_System.md#PLS-012, ContractName:Plans/Plan_Document_System.md#PDS-014, ContractName:Plans/Decision_Log.md#DL-039

## Legacy Audit Format Rule And Supplemental Closure Addendum (2026-11-05)

Jared's answer of 2026-11-05 to stream C's question 7 (DL-334) splits the per-audit completeness failures of the June audits in two: format and schema-evolution errors get a bounded legacy rule, and a real coverage gap gets an append-only supplemental closure pass. This addendum loosens the per-audit check for those June directories only, and says exactly where the loosening stops.

### PLS-026 - Legacy Audit Format Rule And Supplemental Closure Passes

```yaml
plan_unit_id: PLS-026
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: The per-audit closure check of scripts/pm-audit-closure.py applies the legacy format rule
  pm.audit_closure.legacy_format.v1 to the 55 audit directories written in June 2026 that the validator names in its
  closed LEGACY_AUDIT_DIRS list, and to no other directory, and only while each is still its historical self - the
  real directory Plans/.audits/<name> with no symlink in its path, whose files match the frozen inventory
  Plans/.audits/_legacy_format_inventory.json (pinned by SHA-256 in the validator; only repair_closure_matrix.jsonl
  may grow, by appended lines, and only its frozen rows count as historical). Appended matrix rows, files added after
  the freeze (a new report, source artifact or matrix), new content under a listed name, edited historical files and
  any symbolically linked input get the full rules, and a run that lists the closure matrix, the audit report, the
  effective status, the scope manifest or the impact matrix as a source artifact gets the full rules for the whole
  directory, since each of those files is checked in its own role. The rule decides from what each check recorded about the error
  (the file it read, the row, the kind of error and the fields involved), never from the message text, so no file
  name or message content can make one error pass for another. For those directories only, it reports these format and
  schema-evolution errors as one warning per directory instead of as errors - missing or empty audit_id, ledger_id,
  baseline_ref, subject_ref or observation_ref; an absent audit_scope_manifest.jsonl or repair_impact_matrix.jsonl,
  and the scope manifest's family coverage while that file is absent, but only while every report and source
  artifact the check reads is frozen; audit-finding and closure-matrix row fields
  that came with the newer schema (finding_family, the identity lists, repair_required, finding_level, finding_key)
  when the row lacks them; finding keys built by the older key algorithm (for a closure-matrix row, only when its
  identity fields give the same deterministic key as the identity fields of the registry closure it links to); an
  audit_report.json without repair_required_count or without a status; and historical closure rows over source rows
  that the compatibility inference, not an explicit repair_required or finding_level field on any row with that key,
  treats as non-actionable. In those directories, when the run requests none of those companion files as a source
  and reads no input through a symlink, and only for a frozen file other than the closure matrix, the compatibility
  inference also reads four older words as passed (DL-340) - the claim statuses
  pass, supported_by_source_atoms and previously_closed, and a validator result whose status is expected_fail when its
  command is one of the five governance commands the June audits expected to fail on stale generated files
  (pm-plans-verify.py run-gates, verify-spec-lock, validate-evidence and validate-plan-graph, and pm-shard-plans.py
  --check). Every other field of such a row (an issue list, an overclaim list, a failing status) keeps its meaning,
  and every other expected_fail result stays actionable. The rule never excuses a missing
  closure row or any other substantive gap. An uncovered actionable source row, a missing closure matrix, a closure
  row without its source row, status, evidence, reason or registry closure, a registry link that does not hold,
  missing evidence, a stated status that contradicts the computed one, an artifact that is present but incomplete,
  and every message the rule does not name stay errors. Audits written from July 2026 on, and any audit directory
  added later, are checked under the full rules; no directory joins the list after 2026-11-05. An uncovered
  actionable row is closed only by an append-only supplemental closure pass, which appends one closure row that meets
  the full current matrix-row schema, names a registry closure whose finding covers that source row or appends a new
  registry row, cites anchored evidence at a named commit, and records the pass, its decision and its blind reviews
  in a supplemental_closure_pass record in the audit directory. No existing matrix or registry row is edited.
  A supplemental closure pass may also correct a frozen closure row whose registry link does not hold (DL-511). It
  appends one row that meets the full current matrix-row schema, closes the same source row with the same
  closure_status, links a registry closure whose finding identity it shares, and names the one frozen row it replaces
  in replaces_matrix_line, with replaces_row_sha256 (the SHA-256 of that row's exact line) and a replacement_reason.
  Its supplemental_closure_pass record pins the rows that were frozen when the pass began (matrix.original_rows and
  matrix.original_sha256) and lists the replacement once (replaces_matrix_line, appended_line and
  appended_row_sha256). The frozen row stays byte-identical as history, and the per-audit check judges the replacing
  row's registry link instead of the frozen row's; every other check of the frozen row and its coverage of its source
  row stand, and the replacing row adds no coverage, status count or over-coverage of its own. A replacement holds
  only when the named line is a frozen row inside the pinned prefix (and, in a directory under the legacy rule, one of
  its historical rows) rather than a missing line, an appended row or another replacement, its bytes still match, no
  other row names the same line, and the replacing row's own registry link holds with an identity that gives the
  registry closure's deterministic key. Otherwise the replacement is an error and both rows are judged as they stand.
  A replacement is never itself replaced, and a registry link that does not hold stays an error for every frozen row
  that no valid replacement names and for every replacing row.
gui_related: false
gui_classification_reason: Governs audit-closure validation of historical audit directories; no GUI surface.
depends_on:
- PDS-014
- PLS-012
- PLS-025
unblocks: []
acceptance_criteria:
- python3 scripts/pm-audit-closure.py self-test passes, covering the closed list and its pre-July dates, symlinked
  leaves and parents, external and unlisted directories, edited historical files and matrix prefixes, a changed
  inventory pin, appended matrix rows, a historical row whose identity disagrees with its registry closure, a
  companion file listed as a source artifact, duplicate
  validator-result names with a stated classification, every demoted and every kept kind, the conditions on report status, scope
  manifest and over-coverage, explicit versus inferred over-coverage, the single warning, and that a listed and a
  July directory with the same files produce the same messages, only classified differently.
- On the repository, every audit directory outside the list reports exactly the errors and warnings it reported
  before the rule, and in each listed directory the kept and the demoted errors together equal the errors before.
- audit-20260619-002-prd-planning-wizard-head-semantic-fidelity validates with --require-closure-matrix and
  --require-effective-status after its supplemental closure pass.
- python3 -m unittest tests/test_pm_audit_closure.py covers a valid replacement, a frozen row whose registry link does
  not hold and that nothing replaces, an unknown line, a line outside the pinned prefix, a non-frozen target, duplicate
  and chained replacements, a replacing row whose own registry link or identity does not hold, unbound frozen bytes,
  a missing pass record or one that does not list the replacement, a changed source row or closure_status, and that a
  replacing row adds no over-coverage.
- In audit-20260617-006-semantic-closure-registry-fidelity, appended rows replace closure-matrix lines 22 and 23 and
  link new registry closures under the corrected owners, and validate --require-closure-matrix no longer reports
  those two registry links.
validation_surfaces:
- python3 scripts/pm-audit-closure.py self-test
- python3 scripts/pm-audit-closure.py validate --audit-dir Plans/.audits/<audit_id> --require-closure-matrix
- python3 -m unittest tests/test_pm_audit_closure.py
risk_class: governance_integrity
reasoning_tier: high
context_scope: semantic_audit_closure
implementation_surfaces:
- scripts/pm-audit-closure.py
- Plans/.audits/audit-20260619-002-prd-planning-wizard-head-semantic-fidelity/repair_closure_matrix.jsonl
- Plans/.audits/audit-20260619-002-prd-planning-wizard-head-semantic-fidelity/supplemental_closure_pass-20261105.json
- Plans/.audits/_legacy_format_inventory.json
- Plans/.audits/audit-20260617-006-semantic-closure-registry-fidelity/repair_closure_matrix.jsonl
- Plans/.audits/audit-20260617-006-semantic-closure-registry-fidelity/supplemental_closure_pass-20261114.json
- tests/test_pm_audit_closure.py
node_compile_hint:
  mode: contract_specification
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- 'Jared, 2026-11-05, "approve all" (T3 thread 1338d738-7bb4-47b2-852e-38a876cb8521, 2026-11-05T02:48:03Z), answering
  stream C question 7 in share/puppet-master/2026-11-04-program/streams/C-REPORT.md'
- Plans/Decision_Log.md#DL-334
- 'Jared, 2026-11-14 3:39 PM EST, card C-A006 answer A, "Change the rule so a correction can replace a frozen record"
  (signed answer /mnt/Cursor/agent-reports/v1/answers/vm.pm-closure-lead--C-A006.json)'
- Plans/Decision_Log.md#DL-511
preserved_exact_tokens:
- pm.audit_closure.legacy_format.v1
- LEGACY_AUDIT_DIRS
- _legacy_format_inventory.json
- supplemental_closure_pass
- never excuses a missing closure row or any other substantive gap
- replaces_matrix_line
- replaces_row_sha256
- replacement_reason
negative_constraints:
- The legacy format rule never excuses a missing closure row or any other substantive gap.
- No audit directory joins LEGACY_AUDIT_DIRS after 2026-11-05.
- A supplemental closure pass never edits or removes an existing matrix or registry row.
- A replacement never edits the frozen row it replaces, and a replacement is never itself replaced.
- A registry link that does not hold stays an error for every frozen row that no valid replacement names.
owner_hints:
- Plans/Planning_Ledger_System.md
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md#PLS-026, ContractName:Plans/Plan_Document_System.md#PDS-014, ContractName:Plans/Planning_Ledger_System.md#PLS-025, ContractName:Plans/Decision_Log.md#DL-334, ContractName:Plans/Decision_Log.md#DL-511

### PLS-027 - Append-Only Audit Correction Records

```yaml
plan_unit_id: PLS-027
unit_type: requirement
status: accepted
owner_doc: Plans/Planning_Ledger_System.md
canonical_text: >-
  An audit may add one audit_correction-<YYYYMMDD>.json with schema_id
  pm.audit_closure.audit_correction.v1 under DL-470. The receipt names its audit, date and Decision Log
  reference, binds audit_report.json, repair_closure_matrix.jsonl and every standard source artifact by SHA-256,
  and gives a reason for each correction. It may only correct the historical status to BLOCKED when the original
  computed repair_required_count is positive, or identify matrix-covered source rows that never needed repair.
  historical_status is null or contains from, to and reason; a row-only correction leaves the report's status
  field exactly as recorded, including an omitted field. In non_actionable_rows, atom-matrix and other non-validator
  JSONL rows carry only source_artifact, source_row and reason and keep the automatic non-actionability and matrix-coverage check.
  For validator_results.json results.<name> and invalid_invocations.<name>, "never needed a fix" is an owner
  judgment, per record, named in the cited accepted Decision Log unit's owner_named_rows list and pinned in both
  that list and the receipt by record_sha256. The receipt's validator-row pins must equal the decision's list for
  that audit exactly. Each pin is the SHA-256 of canonical JSON encoded as UTF-8:
  json.dumps(record, sort_keys=True, separators=(",", ":"), ensure_ascii=False), with no trailing newline;
  duplicate JSON keys and non-finite numbers are refused. A named record must exist exactly once; duplicate names
  are refused as ambiguous. The code checks the pin, matrix coverage and its own classifier; it does not prove
  cleanliness from free-form fields or snapshots. The validator requires the complete standard source selection,
  independently computes actionability, rejects actionable, nonexistent, uncovered or duplicate listed rows, and
  applies nothing on any invalid receipt. v1 JSONL addresses are canonical positive physical line numbers.
  Unknown receipt schemas or fields, mismatched or missing hashes, symlinked bound inputs or receipts, invalid dates,
  other corrections and multiple correction files fail closed. Only the listed non-actionable over-coverage is
  excused; missing coverage and every matrix, evidence, registry and legacy-format check keep their force.
  The presence of a correction file removes PLS-026's legacy over-coverage demotion for that audit.
  Validation shows both the historical and corrected status. Corrected history participates in the effective
  status projection while its recorded value remains visible. The receipt rewrites no historical file, source
  classification, closure status, registry row or evidence hash and grants no semantic closure. Real repairs and
  terminal projections are checked separately; registry supersession still requires PLS-025.
gui_related: false
gui_classification_reason: Audit correction receipts and validation have no GUI surface.
depends_on: [PLS-012, PLS-025, PLS-026]
unblocks: []
acceptance_criteria:
- self-test covers valid status and row corrections, unchanged historical bytes, each fail-closed rule, missing coverage,
  unlisted over-coverage, partial source selection and historical versus effective status.
- audit-20260619-004 preserves its June files and all 21 matrix rows, corrects its original status to BLOCKED,
  identifies exactly 16 owner-judged rows that never needed a fix and still requires the five actionable closures.
validation_surfaces:
- python3 scripts/pm-audit-closure.py self-test
- python3 scripts/pm-audit-closure.py validate
risk_class: governance_integrity
reasoning_tier: high
context_scope: semantic_audit_closure
implementation_surfaces:
- scripts/pm-audit-closure.py
- Plans/.audits/audit-20260619-004-prd-planning-wizard-post-repair-head-fidelity/audit_correction-20261108.json
node_compile_hint:
  mode: contract_specification
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-470
preserved_exact_tokens:
- pm.audit_closure.audit_correction.v1
- audit_correction-<YYYYMMDD>.json
- BLOCKED
- non_actionable_rows
negative_constraints:
- No correction excuses missing coverage or supersedes a registry row.
- No historical file or evidence hash is rewritten by a correction.
owner_hints:
- Plans/Planning_Ledger_System.md
```

ContractRef: ContractName:Plans/Planning_Ledger_System.md#PLS-027, ContractName:Plans/Decision_Log.md#DL-470
