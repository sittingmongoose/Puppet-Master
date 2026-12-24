# Plan To Node Compilation

> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: "Puppet Master" only. This document owns the PlanUnit-to-node-readiness boundary and the future compiler interface. It does not create WorkNodes.

## 0. Scope

This document defines the safe interface between canonical PlanUnits and executable build planning. The PlanUnit indexing phase still emits only a PlanUnit index and node-readiness report. Runtime PlanCompile may later materialize NodeSeed, WorkGraph, WorkNodeRequest, and WorkNodeRecord artifacts only through the explicit compiler, Executor intake, activation, and certification contracts below; generated index artifacts never create executable queues or final build tasks.

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Plan_Document_System.md

## 1. Boundary

The safe bootstrap flow is:

```text
ledger design atom -> PlanUnit -> PlanUnit index -> node-readiness report -> future NodeSeed / WorkNode compiler -> future native Goal Mode execution
```

The PlanUnit index phase ends at node-readiness reporting. It may analyze blockers, missing dependencies, validation coverage, risk, ambiguity, context scope, implementation surfaces, and gui_related routing inheritance. Runtime PlanCompile is a separate implementation surface: it can draft non-executable NodeSeed candidates, certify a WorkGraph draft, emit WorkNodeRequest records for Executor intake, and materialize WorkNodeRecord objects only after activation. The indexer itself does not create final WorkNodes or executable build tasks.

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Plan_Document_System.md

## 2. PlanUnits

### PNC-001 - Readiness Boundary, Not WorkNode Creation

```yaml
plan_unit_id: PNC-001
unit_type: constraint
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: Plan docs contain stable PlanUnits and compilation hints, not final executable WorkNodes. PlanUnit indexing generates a PlanUnit index and node-readiness report only. Runtime PlanCompile uses the accepted compiler contract to draft NodeSeed candidates, certify WorkGraph and WorkNodeRequest artifacts, and hand accepted requests to Executor; the indexer never emits runtime NodeSeeds, WorkNodes, executable queues, or final build tasks.
gui_related: false
gui_classification_reason: Compiler boundary and execution artifact policy are backend/governance behavior.
depends_on: [PDS-003, PDS-006]
unblocks: [PNC-002, PNC-004, BPM-005]
acceptance_criteria:
  - Plan docs do not embed final executable WorkNodes.
  - Readiness reports do not produce executable build tasks.
  - PlanUnit indexing does not emit NodeSeed candidate artifacts, WorkNodeRequests, or WorkNodes.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Plans/.plan_index/node_readiness_report.json
risk_class: execution_boundary
reasoning_tier: standard
context_scope: plan_to_execution
implementation_surfaces: [Plans/*.md, Plans/.plan_index/node_readiness_report.json]
node_compile_hint: {mode: readiness_only, create_worknodes: false}
source_lineage:
  - pldg-20260703-001-feature-intake:atom-0002
  - pldg-20260610-001-ledger-plan-system:atom-0017
  - pldg-20260610-001-ledger-plan-system:atom-0023
  - pldg-20260610-001-ledger-plan-system:atom-0030
  - pldg-20260610-001-ledger-plan-system:atom-0031
  - pldg-20260610-001-ledger-plan-system:dec-0005
  - pldg-20260610-001-ledger-plan-system:dec-0010
  - pldg-20260610-001-ledger-plan-system:corr-0002
  - source_ref:chat:design-discussion
  - source_ref:chat:user-node-readiness-correction
source_atom_ids:
  - atom-0002
preserved_exact_tokens: ["Plans/Plan_To_Node_Compilation.md", "NodeSeed", "WorkNode", "PlanUnit", "PlanUnit index", "node-readiness report", "Do not create WorkNodes", "not creating the work nodes", "cannot create the work nodes yet", "all the plans are complete", "Do not write canonical Plans yet.", "Do not write canonical Plans until Jared explicitly asks to compile the ledger.", "Do not create or update Plans/.plan_index, WorkNodes, NodeSeeds, executable queues, Spec_Lock, shards, evidence, plan_graph, or auto_decisions."]
negative_constraints:
  - Do not put final WorkNodes directly inside canonical plan docs.
  - Do not generate NodeSeeds or WorkNodes from the PlanUnit index phase.
  - Do not create WorkNodes or executable build tasks during PlanUnit indexing.
  - Do not dispatch NodeSeed candidates or WorkNodeRequests before Executor intake and activation certification.
  - Do not recreate the removed legacy Iced app.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Plan_Document_System.md, Plans/Bootstrap_Planning_Migration.md]
```

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Plan_Document_System.md

### PNC-002 - Compiler Input Metadata

```yaml
plan_unit_id: PNC-002
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  Future compiler inputs come from PlanUnit metadata: depends_on, unblocks,
  implementation surfaces, acceptance criteria, validation surfaces, risk_class,
  reasoning_tier, context_scope, node_compile_hint, and source_lineage.
gui_related: false
gui_classification_reason: Compiler metadata routing is not GUI implementation work.
depends_on: [PDS-003, PNC-001]
unblocks: [PNC-003, PNC-004]
acceptance_criteria:
  - PlanUnit indexes preserve dependency, validation, risk, reasoning, context, implementation surface, and source-lineage metadata.
  - Missing compiler-critical metadata is reported as node-readiness blocker, not silently inferred.
validation_surfaces:
  - Plans/.plan_index/plan_units.jsonl
  - Plans/.plan_index/dependencies.json
  - Plans/.plan_index/node_readiness_report.json
risk_class: compile_correctness
reasoning_tier: standard
context_scope: all_planunits
implementation_surfaces: [Plans/*.md, Plans/.plan_index]
node_compile_hint: {mode: future_compiler_input, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0022
  - source_ref:chat:design-discussion
preserved_exact_tokens: ["depends_on", "unblocks", "risk_class", "reasoning_tier", "context_scope", "node_compile_hint"]
negative_constraints: []
owner_hints: [Plans/Plan_Document_System.md, Plans/Plan_To_Node_Compilation.md]
```

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Plan_Document_System.md

### PNC-003 - Ordering And Capability Hints

```yaml
plan_unit_id: PNC-003
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: The future WorkNode compiler uses PlanUnit build order, dependencies, blockers, unblocks, parallelism, validation dependencies, governance dependencies, and capability/risk fields. Plans expose capability fields; runtime maps those fields to model or CLI choices later.
gui_related: false
gui_classification_reason: Scheduling and model-routing metadata are backend/orchestration behavior.
depends_on: [PNC-002]
unblocks: [PNC-004, PNC-005]
acceptance_criteria:
  - PlanUnits carry enough metadata to support build-order analysis.
  - PlanUnits do not hardcode model names as canonical execution policy.
validation_surfaces:
  - Future compiler dry-run.
  - Node-readiness dependency analysis.
risk_class: scheduling_correctness
reasoning_tier: high
context_scope: future_compiler
implementation_surfaces: [Plans/*.md, future compiler]
node_compile_hint: {mode: capability_metadata, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0024
  - pldg-20260610-001-ledger-plan-system:atom-0025
  - source_ref:chat:design-discussion
preserved_exact_tokens: ["depends_on", "unblocks", "parallelizable_with", "validation dependency", "governance dependency", "reasoning_tier", "implementation_risk", "ambiguity_level", "context_scope"]
negative_constraints:
  - Do not hardcode model names such as a specific GPT model into PlanUnits as canonical execution policy.
owner_hints: [Plans/Plan_To_Node_Compilation.md]
```

## FABLE Residual Plan-To-Node Contract Cleanup Addendum - 2026-07-07

This addendum closes only residual FABLE Critical/High Plan-to-Node contract rows for schema authority and disabled-runtime readiness projections. It does not create WorkNodes, NodeSeeds, executable queues, final node manifests, runtime launches, implementation files, or production build tasks.

### PNC-023 - FABLE Residual NodeSeed Schema And Readiness Boundary

```yaml
plan_unit_id: PNC-023
unit_type: schema_contract
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  The authoritative NodeSeed candidate schema is Plans/plans_to_code_handoff.schema.json#/$defs/node_seed_candidate.
  Prose field lists in Plan_To_Node_Compilation are explanatory summaries only and must not drift into a second schema.
  While the WorkNode compiler remains disabled, generated readiness projections may report blocked_runtime_certification_incomplete
  for runtime certification and hard_disabled for runtime gate state; neither status authorizes WorkNode creation or execution.
gui_related: false
gui_classification_reason: Plan-to-Node schema and readiness projection rules are compiler governance contracts, not visual surfaces.
depends_on: [PNC-004, PNC-010, PNC-012, PNC-014, PNC-016, PNC-019, PNC-021]
unblocks: []
acceptance_criteria:
  - NodeSeed candidate contract references resolve to Plans/plans_to_code_handoff.schema.json#/$defs/node_seed_candidate as the single schema authority.
  - PNC prose field lists are explicitly non-authoritative summaries and must include a schema pointer when they name NodeSeed fields.
  - compile_wave_retry_route uses the schema enum values and records route_kind, reason_code, failed_plan_unit_ids[], retry_after_ms?, and owner_doc_refs[].
  - node_readiness_report may retain node_readiness_status = blocked_runtime_certification_incomplete while plan-to-node runtime gates remain hard_disabled.
  - No PlanUnit index, readiness report, or migration proof output may be interpreted as WorkNode, NodeSeed, executable queue, final node manifest, runtime launch, implementation file, or production build task creation.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py validate-implementation-readiness
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
risk_class: fable_residual_plan_to_node_schema_drift
reasoning_tier: high
context_scope: residual_feature_contract_cleanup
implementation_surfaces:
  - Plans/Plan_To_Node_Compilation.md
  - Plans/plans_to_code_handoff.schema.json
  - Plans/.plan_index/node_readiness_report.json
node_compile_hint:
  mode: residual_node_seed_schema_readiness_boundary
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - fablereport.md:1171
  - fablereport.md:1172
  - fablereport.md:1173
  - Plans/.audits/fable-20260706/buildability_repair_registry.jsonl
source_atom_ids: []
preserved_exact_tokens:
  - "NodeSeed"
  - "node_seed_candidate"
  - "compile_wave_retry_route"
  - "blocked_runtime_certification_incomplete"
  - "hard_disabled"
negative_constraints:
  - Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, runtime launches, implementation files, or production build tasks.
  - Do not treat schema presence, index generation, or migration hashes as runtime certification.
  - Do not introduce a second NodeSeed schema in prose.
owner_hints:
  - Plans/Plan_To_Node_Compilation.md
  - Plans/plans_to_code_handoff.schema.json
```

## Implementation Readiness Gate Addendum - 2026-07-05

This addendum installs a buildability gate for PlanCompile without creating WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, runtime launches, generated governance seal artifacts, or production build tasks.

### PNC-021 - Implementation Buildability Gate Report Boundary

```yaml
plan_unit_id: PNC-021
unit_type: constraint
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  PlanUnit indexes, node-readiness reports, strict runtime contract validators, semantic closure registries,
  schema-file existence, wiring JSON existence, and source-lineage preservation are buildability inputs only.
  They cannot mark PlanCompile, NodeSeed, WorkGraph, WorkNodeRequest, Executor intake, activation, Orchestrator
  projection, or Goal Runtime certification buildable. `Plans/.implementation_readiness/buildability_gate_report.json`
  is the current product-facing implementation-buildability gate report for Planning Wizard and PlanCompile. The report
  remains blocked while any registered blocker row is open or while `Plans/.plan_index/node_readiness_report.json`
  projects node_readiness.hard_disabled for `PNC-019`. The gate may become buildable only after open_blocker_count is
  zero, hard disabled reasons are absent, executable lifecycle certification is complete, source hashes are current,
  and concrete schemas, command wiring, security boundaries, behavioral acceptance, persistence lifecycle,
  currentness, provider stream behavior, structural integrity, owner routing, and executable clean-room lifecycle
  evidence are recorded.
gui_related: false
gui_classification_reason: Defines compiler/readiness boundary and buildability evidence requirements, not visual presentation.
depends_on: [PNC-019, PDS-019, PNC-022]
unblocks: [PWIZ-018, PG-060]
acceptance_criteria:
  - Buildability report remains blocked while PNC-019 executable lifecycle certification is incomplete.
  - buildability_gate_passed=true requires open_blocker_count=0, no hard disabled reasons, executable lifecycle certification complete, and current report source hashes.
  - Node-readiness output and validator success are not treated as runtime buildability proof.
  - Required evidence covers concrete schemas, command wiring, security, behavioral acceptance, persistence, currentness, provider behavior, structure, owner routing, and clean-room lifecycle proof.
  - No NodeSeeds, WorkNodes, executable queues, final node manifests, implementation files, runtime launches, or production build tasks are emitted by this report.
validation_surfaces:
  - python3 scripts/pm-implementation-readiness.py validate
  - python3 scripts/pm-plans-verify.py validate-implementation-readiness
  - python3 scripts/pm-plan-index.py validate
risk_class: false_plancompile_buildability
reasoning_tier: high
context_scope: plancompile_buildability_gate
implementation_surfaces:
  - Plans/Plan_To_Node_Compilation.md
  - Plans/.implementation_readiness/buildability_gate_report.json
  - Plans/.plan_index/node_readiness_report.json
node_compile_hint:
  mode: buildability_gate_report_boundary
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
  - source_ref:chat:2026-07-05-implementation-readiness-buildability-gate
  - Plans/Plan_To_Node_Compilation.md#PNC-019
  - Plans/.plan_index/node_readiness_report.json
preserved_exact_tokens:
  - "PNC-019"
  - "blocked_runtime_certification_incomplete"
  - "buildability_gate_report.json"
  - "concrete schemas, command wiring, security boundaries, behavioral acceptance, and clean-room lifecycle evidence"
negative_constraints:
  - Do not treat source-preservation, schema existence, wiring JSON existence, semantic closure, or validator success as proof of PlanCompile buildability.
  - Do not create product WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, runtime launches, or production build tasks from this gate.
owner_hints:
  - Plans/Plan_To_Node_Compilation.md
  - Plans/Plan_Document_System.md
  - Plans/Planning_Wizard.md
  - Plans/Progression_Gates.md
```

### PNC-022 - PNC-019 Bootstrap Authority And Lifecycle Harness Boundary

```yaml
plan_unit_id: PNC-022
unit_type: constraint
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  Tier 0A may specify controlled bootstrap authority for the PlanCompile compiler, PNC-019 lifecycle
  certification harness, and certifier path only. This authority exists solely to make the runtime lifecycle
  certifiable; it does not authorize ordinary product WorkNodes, NodeSeeds, executable queues, final node
  manifests, implementation files, runtime launches, or production build tasks. The bootstrap certification
  boundary covers ApprovedPlanPack intake, PlanCompileRun identity, WorkGraph draft generation, WorkNodeRequest
  generation, Executor intake handoff, activation lifecycle, Orchestrator projection, restart/cancel/failure
  paths, receipt/evidence outputs, positive fixtures, and negative fixtures. `bootstrap_authorized=true` means
  only this harness/spec path may be reasoned about; it is not equivalent to compiler_contract_complete,
  executable lifecycle certification, runtime_enabled, ordinary_product_worknodes_allowed, or
  buildability_gate_passed. Ordinary PlanUnits remain `create_worknodes:false`, the node-readiness status remains
  blocked until executable lifecycle certification evidence exists, and any future harness-scoped materialization
  must be unambiguously marked as PNC-019 certification-harness/bootstrap-only.
gui_related: false
gui_classification_reason: Defines a compiler/harness certification boundary rather than visual presentation.
depends_on: [PNC-006, PNC-010, PNC-012, PNC-013, PNC-014, PNC-018, PNC-019]
unblocks: [PWIZ-018, PG-060]
acceptance_criteria:
  - Bootstrap authority is limited to the PlanCompile compiler, PNC-019 certification harness, and certifier path.
  - The lifecycle boundary names ApprovedPlanPack intake, PlanCompileRun identity, WorkGraph draft, WorkNodeRequest, Executor intake, activation, Orchestrator projection, restart/cancel/failure, receipts/evidence, positive fixtures, and negative fixtures.
  - bootstrap_authorized, compiler_contract_complete, certification_harness_specified, executable_lifecycle_certification_complete, runtime_enabled, and ordinary_product_worknodes_allowed remain distinct node-readiness fields.
  - Ordinary product PlanUnits remain create_worknodes:false and ordinary_product_worknodes_allowed:false until executable lifecycle certification is complete.
  - The bootstrap authority does not set buildability_gate_passed=true and does not enable Planning Wizard Approve And Build for ordinary product work.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-implementation-readiness.py validate
  - python3 scripts/pm-plans-verify.py validate-implementation-readiness
risk_class: bootstrap_authority_overreach
reasoning_tier: high
context_scope: pnc019_bootstrap_certification_boundary
implementation_surfaces:
  - Plans/Plan_To_Node_Compilation.md
  - Plans/.plan_index/node_readiness_report.json
  - Plans/.implementation_readiness/buildability_gate_report.json
  - scripts/pm-plan-index.py
  - scripts/pm-implementation-readiness.py
node_compile_hint:
  mode: pnc019_bootstrap_authority
  bootstrap_authorized: true
  bootstrap_scope: pnc019_certification_harness_only
  certification_harness_specified: true
  executable_lifecycle_certification_complete: false
  runtime_enabled: false
  ordinary_product_worknodes_allowed: false
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - source_ref:goal:2026-07-05-tier-0a-pnc019-bootstrap-authority
  - Plans/Plan_To_Node_Compilation.md#PNC-019
  - Plans/.implementation_readiness/readiness_blockers.jsonl#IRB-005
  - Plans/.implementation_readiness/readiness_blockers.jsonl#IRB-011
preserved_exact_tokens:
  - "ApprovedPlanPack intake"
  - "PlanCompileRun identity"
  - "WorkGraph draft generation"
  - "WorkNodeRequest generation"
  - "Executor intake handoff"
  - "activation lifecycle"
  - "Orchestrator projection"
  - "restart/cancel/failure paths"
  - "positive fixtures"
  - "negative fixtures"
  - "ordinary_product_worknodes_allowed"
negative_constraints:
  - Do not treat PNC-019 bootstrap authority as implementation buildability.
  - Do not enable ordinary product WorkNodes, NodeSeeds, executable queues, final node manifests, runtime launches, implementation files, or production build tasks from this authority.
  - Do not close IRB-005 runtime_lifecycle or IRB-011 clean_room_harness until executable lifecycle proof exists.
owner_hints:
  - Plans/Plan_To_Node_Compilation.md
  - Plans/Executor_Protocol.md
  - Plans/Goal_Runtime_System.md
  - Plans/Orchestrator_Page.md
  - Plans/Automated_Testing_System.md
```

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md

### PNC-004 - Node-Readiness Report Contract

```yaml
plan_unit_id: PNC-004
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: The node-readiness report catalogs whether PlanUnits are ready for runtime PlanCompile, why they are blocked, which dependencies or validators are missing, and whether the compiler contract is complete. It is an analysis artifact only and never materializes NodeSeed, WorkGraph, WorkNodeRequest, WorkNodeRecord, queue, or final build-task artifacts.
gui_related: false
gui_classification_reason: Readiness report generation is backend/governance behavior.
depends_on: [PNC-001, PNC-002, PNC-003, PDS-006]
unblocks: [BPM-005]
acceptance_criteria:
  - If Plans are incomplete, readiness status records blocked_plans_incomplete.
  - If the PlanCompile compiler contract is incomplete, readiness status records blocked_compiler_contract_incomplete; once PNC-007 is accepted, runtime_enablement_status records the compiler contract as complete, but readiness remains blocked_runtime_certification_incomplete until the PNC-019 executable lifecycle certification harness passes and records evidence.
  - The report preserves gui_related routing inheritance without creating WorkNodes.
validation_surfaces:
  - Plans/.plan_index/node_readiness_report.json
  - python3 scripts/pm-plan-index.py validate
risk_class: false_completion
reasoning_tier: standard
context_scope: plan_index
implementation_surfaces: [Plans/.plan_index/node_readiness_report.json]
node_compile_hint: {mode: readiness_report_only, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0026
  - pldg-20260610-001-ledger-plan-system:atom-0031
  - pldg-20260610-001-ledger-plan-system:dec-0010
  - source_ref:chat:design-discussion
  - source_ref:chat:user-node-readiness-correction
preserved_exact_tokens: ["node_readiness_report.json", "PlanUnit index", "node-readiness report", "blocked_compiler_contract_incomplete", "runtime_disabled", "Do not create WorkNodes"]
negative_constraints:
  - Do not create WorkNodes or executable build tasks during PlanUnit indexing.
owner_hints: [Plans/Plan_Document_System.md, Plans/Plan_To_Node_Compilation.md, Plans/Bootstrap_Planning_Migration.md]
```

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Plan_Document_System.md

### PNC-005 - GUI Routing Inheritance

```yaml
plan_unit_id: PNC-005
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: Future NodeSeeds and WorkNodes inherit gui_related from source PlanUnits. If gui_related is true and separate GUI model routing is enabled, the orchestrator routes the task to the configured GUI-capable model or CLI; otherwise it uses the default model.
gui_related: false
gui_classification_reason: This is backend/orchestration routing behavior; PDS-007 owns the user-visible setting and is gui_related true.
depends_on: [PDS-003, PDS-007, PNC-003]
unblocks: []
acceptance_criteria:
  - Future node artifacts preserve gui_related exactly from source PlanUnits.
  - Routing policy uses a configurable GUI-capable model/CLI without hardcoding a vendor or model name.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future compiler tests.
  - Future routing-policy tests.
risk_class: routing_mismatch
reasoning_tier: standard
context_scope: future_compiler_and_runtime
implementation_surfaces: [future NodeSeed compiler, future WorkNode compiler, future runtime router]
node_compile_hint: {mode: inherit_gui_related, route_to_gui_model_if_enabled: true, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0032
  - pldg-20260610-001-ledger-plan-system:atom-0033
  - pldg-20260610-001-ledger-plan-system:atom-0034
  - pldg-20260610-001-ledger-plan-system:dec-0009
  - pldg-20260610-001-ledger-plan-system:corr-0003
  - source_ref:chat:user-gui-classification-correction
  - source_ref:chat:user-gui-routing-native-setting
  - source_ref:chat:user-gui-routing-bootstrap-native
preserved_exact_tokens: ["NodeSeeds", "WorkNodes", "gui_related", "route_to_gui_model_if_enabled", "use different model for GUI elements?", "GUI model", "Antigravity", "Cursor"]
negative_constraints:
  - Do not hardcode Antigravity, Cursor, or any specific model name into canonical PlanUnits as the only routing option.
  - Do not expose a highly granular GUI/UI/icon/image routing taxonomy in the product UI.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Plan_Document_System.md]
```

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Plan_Document_System.md

### PNC-006 - Native Goal Mode Compiler Handoff

```yaml
plan_unit_id: PNC-006
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: Future Planning Wizard uses native Goal Mode invisibly for ledger-to-Plans transfer, Plans-to-node conversion after this compiler contract is complete, and audit. Assistant chat can invoke Goal Mode visibly for arbitrary execution tasks.
gui_related: false
gui_classification_reason: Goal handoff and compiler orchestration are not GUI implementation work.
depends_on: [PLS-008, PNC-001]
unblocks: []
acceptance_criteria:
  - Native Goal handoff respects the readiness boundary and does not create nodes before compiler completion.
  - Audit remains a distinct phase from compilation and execution.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future native Goal integration tests.
  - Future compiler boundary tests.
risk_class: phase_boundary
reasoning_tier: standard
context_scope: native_future
implementation_surfaces: [future Planning Wizard, future Goal Mode service, future compiler]
node_compile_hint: {mode: future_native_goal_handoff, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0029
  - source_ref:chat:design-discussion
preserved_exact_tokens: ["Planning Wizard", "Chain Wizard", "native Goal Mode", "ledger-to-Plans", "Plans to work nodes", "audit"]
negative_constraints:
  - Chain Wizard is retained only as retired compatibility/source-lineage terminology and must not name the current product.
stale_retired_dispositions:
  - Chain Wizard in source lineage is retired; active current-product prose uses Planning Wizard.
owner_hints: [Plans/Planning_Ledger_System.md, Plans/Plan_To_Node_Compilation.md]
```

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Planning_Ledger_System.md


### PNC-008 - Node-Readiness Report Field Contract

```yaml
plan_unit_id: PNC-008
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: The node-readiness report is a generated analysis artifact with status, status_reason, source_plan_unit_index, plan_unit_count, missing_required_metadata, dependency_graph_summary, build_order_blockers, risk_and_reasoning_summary, gui_related_units, runtime_enablement_status, no_worknodes_created, and next_required_action. It may recommend grouping questions, but it must never create NodeSeed candidates or WorkNodes; runtime node artifacts belong only to PlanCompile/Executor activation after source indexes, acceptance units, strict schemas, and certification gates are current.
gui_related: false
gui_classification_reason: Readiness report structure and routing analysis are backend/orchestration behavior.
depends_on: [PNC-001, PNC-002, PNC-003, PNC-004, PNC-005]
unblocks: [BPM-005]
acceptance_criteria:
  - The report exposes dependency/build-order blockers separately from model/capability risk.
  - The report lists gui_related PlanUnits so future routing can inherit the boolean.
  - The report explicitly states no_worknodes_created=true for index generation even when the compiler contract is complete.
validation_surfaces:
  - Plans/.plan_index/node_readiness_report.json
  - Future node-readiness validator.
risk_class: false_node_generation
reasoning_tier: standard
context_scope: plan_index
implementation_surfaces: [Plans/.plan_index/node_readiness_report.json]
node_compile_hint: {mode: readiness_report_schema, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0039
  - source_ref:chat:implementation-readiness-review
preserved_exact_tokens: ["status", "status_reason", "source_plan_unit_index", "plan_unit_count", "missing_required_metadata", "dependency_graph_summary", "build_order_blockers", "risk_and_reasoning_summary", "gui_related_units", "runtime_enablement_status", "blocked_compiler_contract_incomplete", "runtime_disabled", "no_worknodes_created", "next_required_action"]
negative_constraints:
  - Do not create NodeSeed candidates from a readiness report.
  - Do not create WorkNodes from node-readiness output.
owner_hints: [Plans/Plan_To_Node_Compilation.md]
```

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md

## 4. Runtime Compiler Algorithm And Enablement

The PlanUnit-to-NodeSeed-to-WorkNode compiler contract is accepted for implementation. This acceptance authorizes builders to implement the compiler, schemas, and validators; it does not cause this docs/index repair to emit runtime artifacts, queues, implementation files, or WorkNodes.

```yaml
plan_unit_id: PNC-007
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  Runtime PlanCompile is accepted as an implementation contract by a deterministic PlanUnit to NodeSeed to WorkGraph to WorkNodeRequest to Executor intake boundary. The compiler reads the frozen PlanUnit index, acceptance-unit index, dependencies, implementation-surface classifications, validation surfaces, source-control/project context snapshot, and runtime policy snapshot. It excludes retired, source-lineage-only, explicit future, and out-of-scope PlanUnits; converts accepted implementation PlanUnits into non-executable NodeSeed candidates with source PlanUnit refs, acceptance refs, objective, owner area, typed implementation surfaces, read/write candidates, validators, risk, reasoning tier, gui_related, capability requirements, and dependency refs; runs NodeSeed review for coverage, exclusion disposition, missing validators, authority, and sizing; constructs a WorkGraph draft using only typed executable-order edges; emits WorkNodeRequest records only after graph certification; hands requests to Executor intake for source-control, authority, model, test, and scheduler validation; and allows WorkNodeRecord materialization only inside the activation transaction after Executor intake is accepted. The readiness-guard removal path is: PNC-007 accepted, CV-287 concrete event registration accepted, runtime artifact schemas materialized or future-scoped, dependency graph acyclic, strict handoff/runtime validators green, PNC-019 executable lifecycle certification harness passed with recorded evidence, and node-readiness reporting runtime_enablement_status.compiler_contract_complete=true plus executable_lifecycle_certification_complete=true while no index-generated WorkNodes are emitted.
gui_related: false
gui_classification_reason: Runtime compiler algorithm design is backend/orchestration behavior.
depends_on: [PNC-001, PNC-002, PNC-003]
unblocks: [PNC-009, PNC-010, PNC-012, PNC-013, GRS-024]
acceptance_criteria:
  - The compiler algorithm names deterministic inputs, excluded dispositions, NodeSeed candidate fields, review gates, WorkGraph draft construction, WorkNodeRequest emission, Executor intake, and activation.
  - PlanUnit index generation reports compiler_contract_complete=true when Plans are otherwise ready, but reports runtime_enabled=false and executable_lifecycle_certification_complete=false until the PNC-019 harness has passed and recorded evidence, while still reporting no_worknodes_created=true and nodeseed_candidates_created=false for index generation.
  - Runtime artifacts are produced only by implemented PlanCompile/Executor/Goal Runtime flows, never by editing Plans or regenerating Plans/.plan_index.
  - Accepted runtime flow does not depend on unresolved deferred PlanUnits.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Plans/.plan_index/node_readiness_report.json
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
  - python3 scripts/pm-plans-verify.py validate-prd-planning-runtime-contracts
risk_class: compiler_algorithm_contract
reasoning_tier: high
context_scope: runtime_compiler
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/plans_to_code_handoff.schema.json, Plans/prd_planning_runtime_contracts.json, Plans/.plan_index/node_readiness_report.json]
node_compile_hint: {mode: compiler_contract_complete, create_worknodes: false, create_nodeseeds: false, runtime_enabled: false, compiler_contract_complete: true, runtime_blocked_until: executable_lifecycle_certification_evidence}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0030
  - pldg-20260610-001-ledger-plan-system:q-0001
  - source_ref:chat:plan-to-node-deferred
preserved_exact_tokens: ["PlanUnit index", "node-readiness report", "NodeSeed", "WorkNode"]
negative_constraints:
  - Do not generate NodeSeeds, WorkNodes, executable queues, final node manifests, implementation files, or production build tasks from this documentation repair or from PlanUnit index generation.
  - Do not let PlanCompile bypass Executor intake, activation, or Auditor verification receipts.
owner_hints: [Plans/Plan_To_Node_Compilation.md]
```

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md

### PNC-009 - Orchestrator Runtime Object And Compiler Boundary

```yaml
plan_unit_id: PNC-009
unit_type: constraint
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  Canonical Plans may reference owner-defined Orchestrator-facing WorkGraph, WorkNode, WorkNodeReceipt, and CapabilityLane concepts for future implementation, but Plan_To_Node_Compilation owns only the compiler artifact boundary. Plan/PlanUnit, Node Graph, and Run Graph surfaces may display readiness, blockers, gui_related, receipt status, and compiler contract state from owner projections, but they do not create executable runtime artifacts. Ledger-to-Plans compilation and PlanUnit indexing must not emit executable queues, final node manifests, final build tasks, production build tasks, actual WorkNode artifacts, or NodeSeed candidates before this compiler contract defines those artifacts.
gui_related: false
gui_classification_reason: Compiler artifact boundaries and readiness-only contracts are backend/governance behavior, not visual presentation.
depends_on: [PNC-001, PNC-004, PNC-007, PNC-008]
unblocks: [GRS-026, OP-022, EP-098, RGV-012]
acceptance_criteria:
  - Design-time WorkNode concepts in Plans do not create executable WorkNode artifacts.
  - PlanUnit indexes and node-readiness reports remain readiness-only.
  - Missing executable compiler schema keeps NodeSeeds, WorkNodes, executable queues, final node manifests, final build tasks, and production build tasks absent.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Plans/.plan_index/node_readiness_report.json
risk_class: false_node_generation
reasoning_tier: high
context_scope: plan_to_node_orchestrator_runtime_boundary
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/Plan_Document_System.md, Plans/Run_Graph_View.md, Plans/FinalGUISpec.md, Plans/Orchestrator_Page.md, Plans/Executor_Protocol.md]
node_compile_hint: {mode: orchestrator_runtime_object_boundary, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0004
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0017
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0070
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0085
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0086
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0104
  - pldg-20260616-002-orchestrator-goal-runtime-flow:dec-0016
  - pldg-20260616-002-orchestrator-goal-runtime-flow:dec-0027
  - pldg-20260616-002-orchestrator-goal-runtime-flow:dec-0029
preserved_exact_tokens:
  - "PlanUnit index"
  - "node-readiness report"
  - "NodeSeeds"
  - "WorkNodes"
  - "executable queues"
  - "final build tasks"
  - "compiler contract"
  - "PlanUnit"
  - "Node Graph"
  - "Run Graph"
  - "readiness"
  - "blockers"
  - "gui_related"
  - "receipt status"
  - "do not emit executable queues"
negative_constraints:
  - Do not create NodeSeeds or WorkNodes during this Orchestrator design compile unless the compiler contract is completed first.
  - Do not create executable WorkNodes from Plan/PlanUnit pages before the compiler contract exists.
  - Do not treat design-time WorkNode terms as permission to create runtime work artifacts.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Plan_Document_System.md, Plans/Run_Graph_View.md, Plans/FinalGUISpec.md, Plans/Orchestrator_Page.md, Plans/Executor_Protocol.md]
```

## 5. Compilation Coverage

| Ledger atom | Disposition |
| --- | --- |
| atom-0017 | PNC-001 |
| atom-0022 | PNC-002 |
| atom-0023 | PNC-001 |
| atom-0024 | PNC-003 |
| atom-0025 | PNC-003 |
| atom-0026 | PNC-004 |
| atom-0029 | PNC-006 |
| atom-0030 | PNC-001, PNC-007 |
| atom-0031 | PNC-001, PNC-004 |
| atom-0032 | PNC-005 |
| atom-0033 | PNC-005; PDS-007 owns the gui_related true user-visible setting PlanUnit. |
| atom-0034 | PNC-005 |
| q-0001 | PNC-007 deferred decision. |
| atom-0039 | PNC-008 |

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md

## Ledger Compile Addendum - pldg-20260617-001-plans-to-code-handoff

### PNC-010 - PlanCompileRun Design-Only State Machine

```yaml
plan_unit_id: PNC-010
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  The current bootstrap/v1 PlanCompileRun is a durable, idempotent, resumable design-only state machine for converting approved Plans and PlanUnits into non-executable NodeSeed candidates, WorkGraph drafts, and WorkNode requests. The state record must carry compile_id, source_plan_set_id, source_plan_index_hash, launch_source, runtime_adapter, status, current_state, current_stage, cursor, last_green_stage, last_green_hashes, blockers, next_required_stage, resume_command_or_action, receipts, and compile_wave_contracts; last_green_stage and next_required_stage are stage_name | null, not free-form strings. Compile waves are bounded subagent assignment contracts: each wave names assignment_id, assigned_agent_role, source_item_refs, read_set, write_set, forbidden_writes, parent_only_writes, result_status, retry_route, resume_ref, durable_evidence_refs, assignment_receipt, completion_receipt, and parent_writeback_required so a parent compiler remains the only writer/adjudicator. retry_route uses the canonical compile_wave_retry_route object with route_kind, target_stage, reason, and optional resume_ref rather than free-form strings; target_stage is a stage_name, except terminal route kinds must use null. The shared compiler core has two adapters, a Codex bootstrap adapter and a native Puppet Master adapter, so the truth model stays shared while execution surfaces differ. Current bootstrap/v1 PlanCompile remains design_only_disabled with automatic_launch_enabled: false, planning_wizard_launch_enabled: false, and codex_bootstrap_launch_enabled: false until an explicit later enablement PlanUnit accepts runtime launch; native_runtime records use the separate PNC-015 branch and must not reinterpret v1 const-false flags as runtime enablement.
  Resume must be possible through a bounded stage card, stage cards, worklists, compile-wave result receipts, and a single goal prompt carrying the compile_id plus current state refs, and the Codex bootstrap adapter may package Codex work packages without native runtime dispatch. Do not depend on the native Puppet Master scheduler for bootstrap. The explicit no-build boundary is No WorkNodes, No NodeSeeds, No executable queues, No final node manifests, and PlanCompile dry-run/non-executable schema examples may be documented but not emitted as runtime work.
gui_related: false
gui_classification_reason: State machine and compiler adapter contracts are backend planning/runtime design, not visual presentation.
depends_on: [PNC-001, PNC-007, PNC-009, SP-231, SP-216]
unblocks: [PNC-011, PNC-012, PNC-013, PNC-014, GRS-028, OP-023, CV-289]
acceptance_criteria:
  - Current bootstrap/v1 PlanCompile stays design_only_disabled until explicit enablement.
  - The shared compiler core owns one truth model with Codex bootstrap and native Puppet Master adapters.
  - Resume is possible from durable state fields, source hashes, blockers, and exact NEXT routing without chat memory.
  - Compile-wave assignment contracts preserve bounded assignments, result status, retry/resume routes, durable evidence, and parent-only writes.
  - The state machine emits no executable WorkNodes, NodeSeeds, queues, final node manifests, implementation files, dispatched GoalRuns, or production build tasks.
  - The storage rows whose owner_doc names this unit are materialized here in the form SP-231 sets, and each of these rows passes SP-231's checks for a single row.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
  - python3 scripts/pm-plans-verify.py validate-prd-planning-runtime-contracts
risk_class: false_node_generation
reasoning_tier: high
context_scope: plancompile_design_state_machine
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: plancompile_design_only_state_machine, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0001
  - pldg-20260617-001-plans-to-code-handoff:atom-0002
  - pldg-20260617-001-plans-to-code-handoff:atom-0003
  - pldg-20260617-001-plans-to-code-handoff:atom-0006
  - pldg-20260617-001-plans-to-code-handoff:atom-0010
  - pldg-20260617-001-plans-to-code-handoff:atom-0056
  - pldg-20260617-001-plans-to-code-handoff:dec-0001
  - pldg-20260617-001-plans-to-code-handoff:dec-0002
  - pldg-20260617-001-plans-to-code-handoff:dec-0003
  - pldg-20260617-001-plans-to-code-handoff:corr-0005
preserved_exact_tokens:
  - "PlanCompileRun"
  - "current_state"
  - "waves"
  - "receipts"
  - "shared compiler core"
  - "Codex bootstrap adapter"
  - "native Puppet Master adapter"
  - "one truth model"
  - "low quality agent"
  - "low context"
  - "resume"
  - "startable from one goal prompt"
  - "source hashes"
  - "exact NEXT routing"
  - "compile_wave_contracts"
  - "parent_only_writes"
  - "durable_evidence_refs"
  - "design_only"
  - "automatic_launch_enabled: false"
  - "planning_wizard_launch_enabled: false"
  - "codex_bootstrap_launch_enabled: false"
negative_constraints:
  - Do not build two unrelated compilers that drift.
  - Do not rely on chat memory or one high-context model remembering the full process.
  - Do not implement PlanCompile as a giant prompt chain.
  - Do not create production WorkNodes, executable WorkGraphs, dispatched GoalRuns, or native queues in this phase.
owner_hints:
  - Plans/Plan_To_Node_Compilation.md
  - Plans/Goal_Runtime_System.md
  - Plans/Executor_Protocol.md
```

### PNC-011 - Low-Context Stage Card Contract

```yaml
plan_unit_id: PNC-011
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
    Each design-only PlanCompile stage has a bounded stage_card with stage_id, purpose, read_files, write_files, forbidden_writes, entry_gate, item_boundaries, exit_gate, success_route, blocked_route, assignment_contract, and parent_writeback_policy so a low-context agent can execute or resume the stage from state after explicit runtime enablement, while the current bootstrap remains non-dispatching. Stage success_route and blocked_route use canonical route objects with route_kind, target_stage, reason, and optional resume_ref, and compile worklist blocked_route uses the same exact target object shape, rather than unrestricted strings. target_stage is a stage_name whenever the route chooses a next stage; terminal route kinds must set target_stage to null. Required stage contracts use the canonical registry: preflight_currentness, scope_selection, planunit_normalization, test_repository_discovery, typed_dependency_analysis, implementation_surface_mapping, work_risk_classification, nodeseed_candidate_drafting, split_merge_sizing, candidate_review, workgraph_construction, worknode_request_construction, check_writing, check_acceptance, final_compile_audit_repair, executor_handoff_certification, activation_transaction, and orchestrator_projection. PNC-043 owns check_writing and check_acceptance.
gui_related: false
gui_classification_reason: Stage cards and resumable worklists are compiler process contracts, not GUI implementation.
depends_on: [PNC-010]
unblocks: [PNC-012, PNC-013, PNC-014]
acceptance_criteria:
  - Every stage names stage_id, read/write/forbidden files, entry and exit gates, item bounds, and exact route objects.
  - A new low-context agent can resume from stage state without rereading the whole repo.
  - Stage cards never authorize WorkNodes, NodeSeeds as runtime artifacts, queues, implementation files, or production build tasks.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-plans-verify.py validate-prd-planning-runtime-contracts
risk_class: low_context_resume_failure
reasoning_tier: high
context_scope: plancompile_stage_cards
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: low_context_stage_cards, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0004
  - pldg-20260617-001-plans-to-code-handoff:atom-0005
  - pldg-20260617-001-plans-to-code-handoff:dec-0002
preserved_exact_tokens:
  - "preflight/currentness"
  - "PlanUnit normalization"
  - "dependency/cycle analysis"
  - "work type and effort classification"
  - "NodeSeed candidate synthesis"
  - "WorkGraph draft"
  - "WorkNode request emission"
  - "stage_card"
  - "entry_gate"
  - "exit_gate"
  - "item_boundaries"
negative_constraints:
  - Do not ask an agent to reason over the full Plan index when a bounded worklist can be used.
owner_hints:
  - Plans/Plan_To_Node_Compilation.md
  - Plans/Planning_Ledger_System.md
```

### PNC-012 - NodeSeed Candidate And Review Gate Contract

```yaml
plan_unit_id: PNC-012
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  NodeSeed candidates are non-executable intermediate artifacts. They carry source_plan_unit_ids, source_acceptance_unit_ids, objective, owner_area, implementation_surfaces, read_set, write_set_candidates, acceptance_criteria, validator_candidates, dependency_refs, risk_class, reasoning_tier, work_type, effort, gui_related, frontend_related, capability_requirements, authority policy, sizing, status, and blockers. The NodeSeed review gate proves coverage, excluded dispositions, acceptance criteria, validators or explicit gaps, bounded write surfaces, dependencies, GUI flags, risk/reasoning/capability metadata, and absence of executable WorkNodes before a WorkGraph draft can be considered. Review decision and reviewer_role use canonical node_seed_review_decision and node_seed_reviewer_role enums rather than free-form strings.
  NodeSeed routing metadata preserves effort_class, capability_lane, and capability_requirements alongside work_type, gui_related, frontend_related, and reasoning_tier before any reviewable candidate can be promoted to a WorkGraph draft.
  A WorkNode is a bounded executable unit that the compiler contract produces only through this review gate, a WorkGraph draft and a WorkNodeRequest admitted at Executor intake (PNC-013); this contract emits none. It is bounded so that low-end agents can execute it where its routing allows: only a node whose work_type and routing tags (effort_class, capability_lane, reasoning_tier) describe small, low-risk, non-GUI implementation may take the Easy, routine jobs route (low_effort_worker, MS-109); review, validation and other checking work and difficult work never take that route (MS-111), and every other node resolves under MS-109 and MS-111 to the job its metadata names, each on the model the user configured for that job. Each WorkNode executes under exact input/output contracts and under write-surface, evidence and verification contracts. Its input/output contracts are the NodeSeed fields source_plan_unit_ids, implementation_surfaces, read_set, write_set_candidates, acceptance_criteria and validator_candidates, which the WorkNodeRequest carries as source PlanUnit refs, implementation surfaces, read/write candidates, acceptance criteria and validator candidates. Its write-surface contract is write_set_candidates, bounded at this review gate. Its evidence and verification contracts are its validator candidates and the WorkNodeRequest test_binding (generated_test_ids, reused_test_ids, completion_commands, expected_artifacts and visual_evidence_required). A WorkNode executor's success covers only its own node: it never certifies global completion, which stays with the final Auditor certification that ends the build order (PNC-013).
gui_related: false
gui_classification_reason: NodeSeed candidates and review gates are compiler artifact contracts, not visual presentation.
depends_on: [PNC-010, PNC-011, PNC-002, PNC-005]
unblocks: [PNC-013, PNC-014, CV-289]
acceptance_criteria:
  - NodeSeed candidates are explicitly non-executable and cannot be dispatched.
  - Review covers coverage, exclusions, acceptance, validators/gaps, write bounds, dependencies, GUI flags, risk/reasoning/capability metadata, and no executable WorkNodes.
  - Candidate contracts preserve gui_related inheritance without creating runtime NodeSeeds.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
  - python3 scripts/pm-plans-verify.py validate-prd-planning-runtime-contracts
risk_class: false_node_generation
reasoning_tier: high
context_scope: nodeseed_candidate_contract
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/Contracts_V0.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: nodeseed_candidate_design_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0013
  - pldg-20260617-001-plans-to-code-handoff:atom-0014
  - pldg-20260617-001-plans-to-code-handoff:atom-0017
  - pldg-20260617-001-plans-to-code-handoff:dec-0005
  - pldg-20260617-001-plans-to-code-handoff:dec-0010
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0017
  - pldg-20260616-002-orchestrator-goal-runtime-flow:corr-0012
preserved_exact_tokens:
  - "NodeSeed candidate"
  - "non-executable"
  - "source_plan_unit_ids"
  - "acceptance_criteria"
  - "NodeSeed review gate"
  - "coverage"
  - "bounded write surfaces"
  - "absence of executable WorkNodes"
  - "work_type"
  - "gui_related"
  - "effort_class"
  - "reasoning_tier"
  - "capability_lane"
  - "capability_requirements"
  - "WorkNode"
  - "bounded executable unit"
  - "low-end agents"
  - "input/output contracts"
  - "write-surface"
  - "evidence"
  - "verification contracts"
negative_constraints:
  - Do not treat NodeSeeds as final WorkNodes.
  - Do not emit NodeSeed candidates as runtime artifacts in this compile.
  - Do not let WorkNode executors certify global completion.
owner_hints:
  - Plans/Plan_To_Node_Compilation.md
  - Plans/Contracts_V0.md
  - Plans/Models_System.md
  - Plans/Executor_Protocol.md
```

### PNC-013 - WorkGraph Draft And WorkNode Request Contract

```yaml
plan_unit_id: PNC-013
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
    WorkGraph draft is the first executable-shaped artifact but remains reviewable and non-dispatched before Executor intake. It carries nodes, entrypoints, dependency_edges, scheduler_policy, graph_integrity, authority, evidence, and validation_state. When a later explicit runtime enablement exists, PlanCompile may draft WorkNodeRequest records for review, not runnable WorkNodes. Each WorkNode request schema must carry source PlanUnit refs, objective, implementation surfaces, read/write candidates, acceptance criteria, validator candidates, dependency refs, work_type, gui_related, frontend_related, effort_class, reasoning tier, context size, validation cost, risk class, authority risk, user-visible risk, capability_lane, capability_requirements, test_binding, model routing, and ordering metadata. The design-only default build order records discovery, source-control/worktree/safe-point discovery, environment/toolchain setup, contracts/schemas/storage, core runtime/execution, providers/models/settings/permissions, GUI shell/navigation, features, integration/seams, automated tests/browser/device checks, source-control promotion, and final Auditor certification.
    WorkNode request ordering metadata explicitly carries build_phase, dependency_type, depends_on, unblocks, manual_priority, required_before_start, required_after_start, required_before_completion, required_after_completion, parallel_group_id, scheduler_lane, and ordering_reason. Its test_binding includes generated_test_ids, reused_test_ids, completion_commands, browser_session_required, emulator_required, visual_evidence_required, expected_artifacts, flake_policy, test_gap_policy, and manual_only_acceptance_not_allowed when automated evidence is required. The current repair records schema contracts only and emits no NodeSeeds, WorkNodes, executable queues, or build tasks.
    Each request has its own request_id, and dependency_refs, depends_on and EP-105's source_request_id name requests by it. PNC-042 says what else a request carries to its builder. In a request risk_class is the level of the work: low, medium or high.
    Groundwork that several requests need, such as a style sheet, a data store or a helper, is made once, before every request that uses it (Plans/Planning_Wizard.md#PWIZ-156). The first request that needs it makes it when each of the others waits to start for that request for another cause too. Otherwise a unit of its own makes it before all of them. It names a requirement it serves and holds an acceptance item for it, like every other unit. No other groundwork gets a request of its own, except in two kinds of units that a standing rule demands and gives acceptance items: the setup unit (PWIZ-134), which holds those of ATS-407 item 7, and the driver unit (PWIZ-117). Each has a request of its own that builds nothing else. The setup unit comes first, and every other request waits for it. The driver unit follows, and every request whose checks use that driver waits for it. The features come last.
gui_related: true
gui_classification_reason: WorkNode request routing includes GUI/frontend flags and user-visible risk metadata that drive visible routing and testing surfaces.
depends_on: [PNC-012, ATS-003, SP-231]
unblocks: [EP-099, EP-100, EP-101, CV-289]
acceptance_criteria:
  - WorkGraph drafts remain reviewable and cannot dispatch before Executor intake.
  - Native runtime enablement may draft WorkNode requests, not runnable WorkNodes; the current repair emits no runtime artifacts.
  - Requests carry test binding, model routing, ordering, risk, GUI/frontend, authority, and validation metadata.
  - A request without its own request_id, or without the fields PNC-042 lists, is refused, and so is a request that holds no acceptance item.
  - In a plan with a setup unit, a request that does not wait for it is refused. So is a request that does not wait for the driver unit its checks use.
  - Default build order covers discovery, safe points, environment, contracts, runtime, providers, GUI shell, features, integrations, automated checks, promotion, and Auditor certification before execution is accepted, with manual priority and required-before/after start/completion relationships.
  - The storage rows whose owner_doc names this unit are materialized here in the form SP-231 sets, and each of these rows passes SP-231's checks for a single row.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-plans-verify.py validate-prd-planning-runtime-contracts
risk_class: executor_boundary_bypass
reasoning_tier: high
context_scope: workgraph_draft_worknode_request
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/Executor_Protocol.md, Plans/Automated_Testing_System.md, Plans/Models_System.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: worknode_request_design_contract, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0015
  - pldg-20260617-001-plans-to-code-handoff:atom-0016
  - pldg-20260617-001-plans-to-code-handoff:atom-0017
  - pldg-20260617-001-plans-to-code-handoff:atom-0025
  - pldg-20260617-001-plans-to-code-handoff:atom-0026
  - pldg-20260617-001-plans-to-code-handoff:atom-0033
  - pldg-20260617-001-plans-to-code-handoff:dec-0005
  - pldg-20260617-001-plans-to-code-handoff:dec-0010
  - pldg-20260617-001-plans-to-code-handoff:dec-0011
  - "Second reading of plan change B, 2026-12-23, point 11 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/change-b/read-2/RULINGS-2.md)"
preserved_exact_tokens:
  - "WorkGraph draft"
  - "entrypoints"
  - "dependency_edges"
  - "scheduler_policy"
  - "WorkNodeRequest"
  - "Executor intake"
  - "not runnable WorkNodes"
  - "effort_class"
  - "capability_lane"
  - "capability_requirements"
  - "build_phase"
  - "dependency_type"
  - "manual_priority"
  - "required_before_start"
  - "required_after_start"
  - "required_before_completion"
  - "required_after_completion"
  - "parallel_group_id"
  - "scheduler_lane"
  - "ordering_reason"
  - "test_binding"
  - "reused_test_ids"
  - "test capability discovery"
  - "source-control/worktree/safe-point discovery"
  - "environment/toolchain setup"
  - "contracts/schemas/storage"
  - "source-control promotion"
  - "final Auditor certification"
negative_constraints:
  - Do not dispatch from WorkGraph draft before certified Executor intake.
  - Do not let PlanCompile directly dispatch worker execution.
owner_hints:
  - Plans/Plan_To_Node_Compilation.md
  - Plans/Executor_Protocol.md
  - Plans/Contracts_V0.md
```

Persisted PlanCompile, handoff, and certification events consume the canonical EventRecord envelope in `Plans/Contracts_V0.md#EventRecord` and `Plans/event_record.schema.json`. This document may name event semantics, receipts, and PlanCompile artifacts, but it must not copy the EventRecord field set or treat EventRecord schema materialization as runtime enablement.

### PNC-014 - Plans-To-Code Handoff Matrix And Schema Boundary

```yaml
plan_unit_id: PNC-014
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  Plan_To_Node_Compilation owns the Plan Compile side of the Plans-to-Code Handoff Matrix. Every transition from Planning Wizard Approve And Build approval and the PlanApproved handoff into PlanCompileRun state, then through PlanCompile, Executor intake, source-control preflight, dispatch, tests, Auditor verification, repair, promotion, graph completion, and certification must name row_id, transition, source_artifact, destination_artifact, producer, consumer, owner, validator, receipt, schema_payload, retry_route, rollback_route, user_escalation_condition, evidence_refs, and plan_unit_refs. For the current bootstrap/v1 matrix, Plan Compile source authority is the immutable ApprovedPlanPack plus frozen PlanUnit and acceptance-unit indexes; the Planning Wizard ledger remains source and reasoning lineage rather than executable Plan Compile authority. The shared `Plans/plans_to_code_handoff.schema.json` document keeps top-level `schema_id` at `pm.plans_to_code_handoff.v1`; within that stable document identity, the current bootstrap/v1 branch is the historical design_only contract with launch disabled, while PNC-015 owns the runtime-capable v2 native_runtime branch with runtime enablement evidence. PlanCompile and handoff rows consume the Executor-owned `execution_unit_context` contract only by reference through `Plans/Executor_Protocol.md` and `Plans/execution_unit_context.schema.json`; they must not define a local field list, omit schema_version from persisted context payloads, or persist secrets in context payloads. The schema draft in Plans/plans_to_code_handoff.schema.json records handoff_matrix, handoff_row, PlanCompileRun, stage card, compile worklist, NodeSeed candidate, NodeSeed review, WorkGraph draft, WorkNode request, compiler model routing, Codex work package, Codex external GUI-agent request, PlanCompile receipt, automated testing reports, test cases, test run receipts, visual evidence, source-control receipts, WorkNode dispatch/change/completion receipts, Auditor cycle and verification receipts, repair attempt receipts, legacy validation_pass_report compatibility aliases, model resolution receipts, and ExecutorIntakeReport shapes for the disabled design_only branch plus the runtime-aware native_runtime branch; neither branch creates runtime artifacts by itself.
  The PlanApproved handoff records the approval_cas_receipt, transactional outbox requirement, and deterministic idempotency_key over project_id, pack identity/version/hash, PlanningRun revision, topic map version, PlanUnit and acceptance-unit index hashes, testing policy hash, project-context snapshot hash, and final audit/closure hash so approval cannot create duplicate or stale PlanCompileRun state. The handoff matrix names Plans to WorkNodes as a design-only bridge. Do not expose this bridge as a built Puppet Master setting. Its schema boundary is the single `Plans/plans_to_code_handoff.schema.json` draft, whose `$defs` include a concrete strict payload definition for every `artifact_kind` enum value and whose top-level discriminator maps each `artifact_kind` to the matching `payload` schema, including `handoff_matrix`, `handoff_row`, `plan_compile_run`, `node_seed_candidate`, `worknode_request`, `check_acceptance_receipt`, `builder_request`, `test_capability_report`, `source_control_receipt`, `source_control_preflight_receipt`, `worknode_dispatch_receipt`, `auditor_cycle_report` and `validation_pass_report` while preserving source_artifact, destination_artifact, retry_route, rollback_route, and user_escalation_condition fields. Within that single schema_id=v1 draft, current bootstrap/v1 records use the historical design_only branch and runtime-capable v2 records use native_runtime only with runtime enablement evidence. H-001 through H-017 must remain present exactly once, and each row's schema_payload refs must resolve to concrete `$defs` or artifact_kind payloads. The historical per-artifact filename tokens `plan_compile_run.schema.json`, `node_seed_candidate.schema.json`, `worknode_request.schema.json`, and `test_capability_report.schema.json` are compatibility aliases for `$defs` in `Plans/plans_to_code_handoff.schema.json`, not separate schema files. The Goal-owned final certification handoff H-018 is retired by DL-478; workflow-owned Auditor verification and WorkNode completion receipts remain current.
gui_related: false
gui_classification_reason: Handoff matrix and schema boundaries are backend contract and traceability surfaces.
depends_on: [PNC-010, PNC-011, PNC-012, PNC-013, PNC-015, SP-231]
unblocks: [EP-102, GRS-030, POA-048, CV-289]
acceptance_criteria:
  - Every handoff names artifact, owner, validator, receipt, retry, rollback, and escalation route.
  - The schema draft records required artifact families without enabling PlanCompile.
  - The schema draft distinguishes the current bootstrap/v1 design_only branch from the PNC-015 runtime-capable v2 native_runtime branch.
  - The schema draft discriminates payload schemas by artifact_kind and defines every artifact_kind payload under $defs.
  - The row-by-row handoff matrix below maps every required transition to schema_payload, producer, consumer, evidence_refs, and PlanUnit refs.
  - PlanCompile consumes the Executor-owned execution_unit_context schema by reference and does not redefine context fields.
  - "`cmd.plan_compile.open_build` is a route/open or post-build reveal command with projected availability, disabled reason, and explicit receipt; it must not fabricate a PlanCompile success event or claim runtime activation while the branch is design_only."
  - Codex bootstrap external GUI-agent request is documented as a bootstrap artifact only, not a built Puppet Master setting.
  - The storage rows whose owner_doc names this unit are materialized here in the form SP-231 sets, and each of these rows passes SP-231's checks for a single row.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
  - python3 scripts/pm-plans-verify.py validate-prd-planning-runtime-contracts
risk_class: handoff_gap
reasoning_tier: high
context_scope: plans_to_code_handoff
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/Executor_Protocol.md, Plans/execution_unit_context.schema.json, Plans/Contracts_V0.md, Plans/Project_Output_Artifacts.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: handoff_matrix_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260618-001-prd-planning-wizard:atom-0002
  - pldg-20260618-001-prd-planning-wizard:atom-0101
  - pldg-20260618-001-prd-planning-wizard:atom-0102
  - pldg-20260618-001-prd-planning-wizard:atom-0103
  - pldg-20260618-001-prd-planning-wizard:atom-0104
  - pldg-20260618-001-prd-planning-wizard:atom-0105
  - pldg-20260618-001-prd-planning-wizard:atom-0106
  - pldg-20260618-001-prd-planning-wizard:atom-0109
  - pldg-20260617-001-plans-to-code-handoff:atom-0007
  - pldg-20260617-001-plans-to-code-handoff:atom-0011
  - pldg-20260617-001-plans-to-code-handoff:atom-0041
  - pldg-20260617-001-plans-to-code-handoff:atom-0057
  - pldg-20260617-001-plans-to-code-handoff:atom-0060
  - pldg-20260617-001-plans-to-code-handoff:atom-0061
  - pldg-20260617-001-plans-to-code-handoff:dec-0009
  - pldg-20260617-001-plans-to-code-handoff:dec-0017
  - pldg-20260617-001-plans-to-code-handoff:dec-0024
  - pldg-20260617-001-plans-to-code-handoff:dec-0026
source_atom_ids:
  - atom-0002
  - atom-0101
  - atom-0102
  - atom-0103
  - atom-0104
  - atom-0105
  - atom-0106
  - atom-0109
preserved_exact_tokens:
  - "Plan Compile"
  - "Planning Wizard"
  - "Approve And Build"
  - "ApprovedPlanPack"
  - "PlanApproved"
  - "approval_cas_receipt"
  - "transactional outbox"
  - "idempotency_key"
  - "project_id"
  - "pack_hash"
  - "PlanUnit index"
  - "acceptance-unit index"
  - "lineage"
  - "Plans to WorkNodes"
  - "WorkNode requests"
  - "Plans-to-Code Handoff Matrix"
  - "source artifact"
  - "destination artifact"
  - "owner"
  - "validator"
  - "receipt"
  - "retry route"
  - "rollback route"
  - "Plans/plans_to_code_handoff.schema.json"
  - "Plans/execution_unit_context.schema.json"
  - "execution_unit_context"
  - "schema_version"
  - "plan_compile_run"
  - "node_seed_candidate"
  - "worknode_request"
  - "test_capability_report"
  - "source_control_preflight_receipt"
  - "external GUI-agent CLI"
  - "custom CLI providers"
  - "provider_kind"
  - "plan_compile_run.schema.json"
  - "node_seed_candidate.schema.json"
  - "worknode_request.schema.json"
  - "test_capability_report.schema.json"
  - "Antigravity"
  - "Claude Code"
  - "Cursor"
  - "OpenCode"
  - "Codex parent verification"
  - "runtime-aware"
  - "design_only"
  - "native_runtime"
  - "runtime-capable v2"
negative_constraints:
  - Do not treat the Planning Wizard ledger as executable Plan Compile authority.
  - Do not treat the historical bootstrap/v1 design_only branch as runtime enablement.
  - Do not show Executor code-generation progress inside the Plan Compile tab except final handoff status.
  - Do not expose the Codex external GUI-agent bridge as a built Puppet Master setting.
  - Do not compile vague roadmap prose that leaves future agents to infer the contracts.
  - Do not redefine execution_unit_context required fields, optional fields, enum values, or nullability in PlanCompile artifacts.
  - Do not persist execution_unit_context payloads without schema_version or with secrets, tokens, passwords, credentials, API keys, provider auth values, or local machine secrets.
owner_hints:
  - Plans/Plan_To_Node_Compilation.md
  - Plans/Goal_Runtime_System.md
  - Plans/Executor_Protocol.md
  - Plans/execution_unit_context.schema.json
  - Plans/Contracts_V0.md
  - Plans/Project_Output_Artifacts.md
```

#### Plans-To-Code Handoff Matrix Rows

These rows are design-only contract rows. They do not launch PlanCompile, create runtime NodeSeeds, dispatch WorkNodes, create executable queues, write implementation files, or produce production build tasks.

| row_id | transition | source_artifact | destination_artifact | producer | consumer | owner | validator | receipt | schema_payload | retry_route | rollback_route | user_escalation_condition | evidence_refs | plan_unit_refs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| H-001 | Planning Wizard Approve And Build approval to current bootstrap/v1 design-only PlanCompileRun state | immutable ApprovedPlanPack plus frozen PlanUnit and acceptance-unit indexes plus PlanApproved event | current bootstrap/v1 PlanCompileRun state | Planning Wizard Approve And Build / PlanApproved outbox | Plan_To_Node_Compilation | Planning_Wizard + Plan_To_Node_Compilation + Contracts_V0 | ApprovedPlanPack currentness, approval CAS receipt, PlanUnit index hash, acceptance-unit index hash, design_only disabled gate | plan_compile_receipt | plan_compile_run | rerun currentness preflight or reissue PlanApproved from the same approved pack | no runtime mutation to roll back | true product decision, missing Approve And Build approval evidence, missing approval_cas_receipt, stale ApprovedPlanPack hash, or stale PlanUnit/acceptance-unit index hash | ApprovedPlanPack ref, PlanApproved/approval receipt ref, approval_cas_receipt ref, PlanUnit index ref, acceptance-unit index ref, compile state ref | PWIZ-010, PWIZ-014, PNC-010, PNC-015, CV-290, GRS-028, GRS-031 |
| H-002 | Compile state to bounded stage work | PlanCompileRun state | stage_card and compile_worklist | Plan_To_Node_Compilation | low-context compile adapter | Plan_To_Node_Compilation | stage entry/exit gate validation | plan_compile_receipt | stage_card, compile_worklist | regenerate bounded worklist from same source hashes | discard draft worklist | stage cannot name bounded read/write/forbidden surfaces | compile state ref, stage card ref, worklist ref | PNC-010, PNC-011 |
| H-003 | Stage work to non-executable NodeSeed candidate review | compile_worklist | NodeSeed candidate plus NodeSeed review | Plan_To_Node_Compilation | Plan_To_Node_Compilation review gate | Plan_To_Node_Compilation | coverage, exclusions, validators/gaps, GUI flags, no executable WorkNodes | plan_compile_receipt | node_seed_candidate, node_seed_review | split/merge candidate and rerun review | mark candidate excluded or blocked | source PlanUnit ambiguity or authority boundary | candidate ref, review ref, coverage ref | PNC-012 |
| H-004 | Reviewed candidates to WorkGraph draft | approved NodeSeed reviews | WorkGraph draft | Plan_To_Node_Compilation | Executor intake preview | Plan_To_Node_Compilation | graph integrity, dependencies, scheduler policy, authority | plan_compile_receipt | workgraph_draft | repair graph edges or candidate sizing | return to NodeSeed review | irreconcilable dependency cycle or authority conflict | workgraph ref, candidate refs, graph validation ref | PNC-012, PNC-013 |
| H-005 | WorkGraph draft to WorkNode request draft | WorkGraph draft node | non-executable WorkNodeRequest | Plan_To_Node_Compilation | Executor intake | Plan_To_Node_Compilation + Automated_Testing_System + Models_System | request completeness by request_carry_check, test_binding, model routing, ordering, risk, authority | plan_compile_receipt | worknode_request, compiler_model_routing, test_binding, ordering | regenerate request from reviewed graph node; the writer answers the listed holes | return request to graph draft | missing acceptance criteria, missing test capability, or unsafe authority | request ref, model routing ref, test binding ref | PNC-013, PNC-042, ATS-003, MS-111 |
| H-006 | WorkNode request to Executor intake | WorkNodeRequest | ExecutorIntakeReport | Executor intake | Executor scheduler/runtime | Executor_Protocol | graph/source-control/test/model/authority/readiness checks, request_carry_check, and an accepted check_acceptance_receipt for every check | executor_intake_report | executor_intake_report, check_acceptance_receipt | repair request metadata and resubmit intake; a refused check goes back as PNC-043 says | leave request non-runnable | rejected authority, missing source-control preflight, or missing tests | intake report ref, rejected/accepted request refs, check acceptance refs | EP-099, PNC-013, PNC-042, PNC-043 |
| H-007 | Executor intake to source-control preflight | accepted request plus repo/worktree context | source-control preflight and source-control execution context | Executor_Protocol | WorktreeGitImprovement / FileSafe / GitHub optional promotion | Executor_Protocol + WorktreeGitImprovement + FileSafe | repo/worktree/baseline/safe-point policy validation | source_control_preflight_receipt | source_control_preflight_receipt, source_control_receipt | refresh worktree/safe-point context | restore from safe point or block before mutation | missing credential, unsafe dirty state, conflict, or rollback unavailable | repo ref, worktree ref, baseline ref, safe-point ref | EP-100, W-072, F2-189 |
| H-008 | Source-control preflight to safe point | validated source-control preflight | safe-point receipt | WorktreeGitImprovement / FileSafe | Executor_Protocol | FileSafe + WorktreeGitImprovement | safe point created and restorable | safe_point_receipt | safe_point_receipt | retry snapshot/safe-point creation | no mutation after failed safe point | snapshot failure or destructive action without rollback | safe-point ref, restore action ref | EP-100, W-072, F2-189 |
| H-009 | Accepted request to dispatch receipt | accepted request plus preflight/model/test refs | WorkNode dispatch receipt | Executor scheduler/runtime | WorkNode executor | Executor_Protocol | dispatch boundary, capacity, model, authority, test binding, a first run of every check, and a builder who neither wrote nor accepted one | worknode_dispatch_receipt | worknode_dispatch_receipt, check_acceptance_receipt | requeue after transient capacity or model issue | cancel dispatch before mutation or restore safe point | unavailable model/tool, authority block, or capacity exhaustion | dispatch ref, model ref, preflight ref, test binding ref | EP-099, EP-100, EP-101, EP-103, PNC-043 |
| H-010 | Work execution to change receipt | dispatched WorkNode plus safe point | WorkNode change receipt | WorkNode executor | Executor verifier | Executor_Protocol | changed paths, diffs, source-control receipt, test refs | worknode_change_receipt | worknode_change_receipt, builder_request | rerun bounded repair or request graph patch; a builder that needs another file asks first with a builder_request (PNC-044) | restore safe point or revert diff | write-surface violation, conflict, or unreviewable diff | diff refs, changed paths, source-control refs | EP-103, PNC-044, W-072 |
| H-011 | Test capability discovery to test strategy | project surface and WorkNode request | capability/probe/strategy/test case artifacts | Automated_Testing_System | Executor intake and verifier | Automated_Testing_System | capability discovery, probe command, oracle, gap blocker validation | test_capability_report, test_harness_probe_report | test_capability_report, test_harness_probe_report, test_strategy, test_case | probe alternate harness or create deferred test-harness request candidate after enablement | block completion without marking pass | no automated capability, missing runner, or official testing option requires research | capability report ref, probe ref, strategy ref, test case refs | ATS-001, ATS-002, ATS-003 |
| H-012 | Test execution to automated evidence | changed artifact refs plus test strategy | TestRunReceipt and visual evidence | Automated_Testing_System / Executor verifier | Auditor loop and completion certification | Automated_Testing_System + Executor_Protocol | command result, expected artifacts, evidence refs, flake policy, manual-only block | test_run_receipt | test_run_receipt, visual_evidence | rerun or quarantine per flake policy | restore safe point if test reveals unsafe change | required automation unavailable or visual evidence missing | test run ref, screenshots/log refs, visual evidence refs | ATS-004, EP-101 |
| H-013 | Test/source-control evidence to Auditor cycle | change/test/source-control/model receipts | Auditor cycle report and verification receipt | Auditor Model loop | Executor repair/completion | Models_System + Goal_Runtime_System + Executor_Protocol | audit, bounded repair, re-audit until certified or blocked | auditor_verification_receipt | auditor_cycle_report, auditor_verification_receipt | run bounded repair cycle | restore/revert via safe point when repair invalidates source state | critical block, authority boundary, or repair budget exhausted | auditor cycle refs, verification ref, finding refs | MS-110, GRS-028, EP-102, EP-103 |
| H-014 | Legacy validation pass compatibility mirror | Auditor cycle report | legacy validation_pass_report mirror | Project_Output_Artifacts compatibility bridge | import/export/search consumers | Project_Output_Artifacts + Contracts_V0 | compatibility_only true and cycle_report_ref present | validation_pass_report | validation_pass_report | regenerate mirror from canonical Auditor cycle | discard mirror; canonical cycle remains authoritative | legacy import cannot map pass fields to Auditor cycle | cycle report ref, legacy mirror ref | POA-047, CV-289, MS-110 |
| H-015 | Auditor finding to repair attempt | Auditor unresolved finding | repair attempt receipt | Executor repair loop | Auditor re-audit | Executor_Protocol + Goal_Runtime_System | failure signature, repair strategy, changed refs, rerun tests | repair_attempt_receipt | repair_attempt_receipt | choose alternate repair strategy or escalate internal lane | restore last safe point on failed repair | repeated signature, authority boundary, or unsafe external effect | failure signature ref, repair ref, test refs | EP-102, GRS-029 |
| H-016 | Source-control finalization or optional promotion | verified changes and source-control receipts | final source-control or promotion receipt | WorktreeGitImprovement / GitHub optional promotion | Runtime Artifacts / Project_Output_Artifacts projection | WorktreeGitImprovement + GitHub_Integration + FileSafe | local truth, final branch/commit, PR/checks when configured | source_control_finalization_receipt, merge_or_promotion_receipt | source_control_finalization_receipt, merge_or_promotion_receipt | retry merge/promotion after conflicts/check repair | restore safe point or preserve intentional dirty state | credential, remote conflict, failed checks, or irreversible external side effect | branch/commit refs, PR/check refs, local finalization ref | W-072, GI-031, EP-103 |
| H-017 | Terminal WorkNode to completion receipt | change/test/Auditor/source-control receipts | WorkNode completion receipt | Executor_Protocol | Runtime Artifacts / Project_Output_Artifacts projection | Executor_Protocol | terminal status, unresolved findings, receipts complete | worknode_completion_receipt | worknode_completion_receipt | re-open repair loop for unresolved finding | restore/revert failed terminal change | unresolved finding or missing child receipt | completion ref, test refs, source-control refs | EP-103 |

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Automated_Testing_System.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Project_Output_Artifacts.md


## Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260618-001-prd-planning-wizard` into this existing owner or consumer doc. It does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### PNC-015 - Runtime-Capable PlanCompile v2 Boundary

```yaml
plan_unit_id: PNC-015
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: 'The Approved Plan Pack carries a hash-addressed project-context snapshot containing repository identity, host, path, branch, remotes, dirty state, codebase scan facts, test-capability facts, and currentness conditions, and the approval_cas_receipt binds that snapshot to the exact PlanningRun revision, topic map version, pack hash, PlanUnit index hash, acceptance-unit index hash, testing policy hash, and final audit/closure hash shown at final review. Plan Compile and Executor provisioning must compare live repository and environment state against the approved snapshot and route stale facts through bounded re-analysis or recompile rather than executing against invalid assumptions. Keep the current plans-to-code handoff v1 schema_id as the stable shared schema document for the historical design-only contract with launch disabled, and introduce the versioned runtime-capable v2 identity as the native_runtime branch inside that document rather than silently changing v1 branch semantics. The runtime schema includes contract_mode, launch_policy, runtime_adapter, runtime_enablement_ref, and runtime_policy_snapshot_ref; the design_only branch preserves const-false launch gates, while the finished-product native_runtime branch defaults to automatic_after_approval through native_puppet_master_adapter and requires runtime enablement evidence. PlanCompileRun persists stage, cursor,
  bounded worklists, assignment receipts, source hashes, currentness status, blockers, repairs, artifacts, retries, cancellation, supersession, and exact next action across context and process restarts. Changes after approval create successor ApprovedPlanPack versions. A successor version needs no new yes from the user when the transaction shows that it differs from the approved version only in how the work is cut, built and checked, and leaves every requirement, decision and acceptance item of the user as it was. These differences are a journey that PWIZ-114 asks for because the compile split a feature, made only of steps its accepted items already hold; an entry of a must-call list (PWIZ-130); a file or a place of a unit (PWIZ-118); a silencing switch taken out (PWIZ-119); and criteria under an approved deferral (PNC-039). The approval_cas_receipt of that version names the approval it rests on and each such difference, and plan review shows them to the user. Any other difference needs the ordinary approval. During compilation or execution a PlanDiffImpactReport classifies unaffected, already safe, needs recompile, and invalidated lanes and only continues unaffected work when dependencies and write surfaces prove safety. The PlanUnit index/readiness Goal regenerates only allowed Plans/.plan_index outputs, reports exact blockers, and creates no WorkNodes, NodeSeeds, candidates, executable queues, implementation files, or production tasks.'
gui_related: false
gui_classification_reason: Backend, planning, contract, governance, or workflow behavior rather than visual presentation.
depends_on: []
unblocks: [PNC-014, CV-289, CV-290]
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- "`Plans/plans_to_code_handoff.schema.json` carries `contract_mode`, `launch_policy`, `runtime_adapter`, `runtime_enablement_ref`, and `runtime_policy_snapshot_ref` in the `plan_compile_run` schema; its design_only branch preserves const-false launch gates for the current disabled contract, and its native_runtime branch allows automatic_after_approval only with runtime enablement evidence."
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: execution_boundary
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Plan_To_Node_Compilation.md
- Plans/Planning_Wizard.md
- Plans/Contracts_V0.md
- Plans/Executor_Protocol.md
- Plans/FileSafe.md
- Plans/plans_to_code_handoff.schema.json
- Plans/Goal_Runtime_System.md
- Plans/storage-plan.md
- Plans/bootstrap/Codex_Prompts.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0077
- pldg-20260618-001-prd-planning-wizard:atom-0078
- pldg-20260618-001-prd-planning-wizard:atom-0109
- pldg-20260618-001-prd-planning-wizard:atom-0110
- pldg-20260618-001-prd-planning-wizard:atom-0111
- pldg-20260618-001-prd-planning-wizard:atom-0129
- pldg-20260618-001-prd-planning-wizard:atom-0164
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/04-project-context-and-source-control.md#SRC-PROJECT
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/06-approve-build-plan-compile-worknodes.md#SRC-COMPILE
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/09-bootstrap-prompts-and-transfer.md#SRC-PROMPTS
source_atom_ids:
- atom-0077
- atom-0078
- atom-0109
- atom-0110
- atom-0111
- atom-0129
- atom-0164
decision_refs:
- dec-0022
correction_refs: []
preserved_exact_tokens:
- project-context snapshot
- currentness
- revalidate
- stale facts
- design_only
- runtime-capable v2
- contract_mode
- launch_policy
- runtime_adapter
- native_puppet_master_adapter
- PlanCompileRun
- resume
- PlanDiffImpactReport
- unaffected
- needs_recompile
- invalidated
- node_readiness_report
- no WorkNodes
negative_constraints:
- Do not reinterpret existing const-false v1 launch flags as runtime enablement.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/Contracts_V0.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Executor_Protocol.md
- Plans/FileSafe.md
- Plans/plans_to_code_handoff.schema.json
- Plans/Goal_Runtime_System.md
- Plans/storage-plan.md
- Plans/bootstrap/Codex_Prompts.md
```

### PNC-016 - Runtime Stage Cards, Parallel Worklists, And Typed Dependencies

```yaml
plan_unit_id: PNC-016
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: 'Define executable stage cards for preflight and currentness, scope selection, PlanUnit normalization, test and repository discovery, typed dependency analysis, implementation-surface mapping, work and risk classification, NodeSeed candidate drafting, split or merge sizing, independent candidate review, WorkGraph construction, WorkNodeRequest construction, check writing, check acceptance, final compile audit and repair, Executor handoff certification, activation transaction, and Orchestrator projection. Each stage card defines exact inputs, outputs, algorithms, bounded units, read/write authority, required parallelism, validators, retry and repair routes, currentness behavior, terminal states, and evidence/receipt requirements. For broad stages the controller computes a bounded worklist and mandatory minimum parallel assignments, launches read-only subagents, records assignment and completion receipts, and rejects certification when required parallel work is absent. A required broad stage may reduce scope or
  block with a typed runtime-capability error, but it may not silently substitute one broad agent for mandatory parallel analysis or review. Plan Compile distinguishes owner_reference, consumer_reference, contract_dependency, validation_dependency, build_dependency, runtime_prerequisite, required-before-start, required-before-completion, and write-conflict serialization; only executable ordering edges participate in WorkGraph acyclicity. These names give the reason of an edge. ordering.dependency_type in the handoff schema gives its effect: hard and blocks_start let a request start only after the other one is complete, ordering_only and blocks_completion let it complete only after the other one is complete, and soft and parallel_ok set no order. The type holds for every request in depends_on. required_before_start and required_before_completion name requests with the first and the second effect, whatever the type. build_dependency, runtime_prerequisite, required-before-start and write-conflict serialization become hard. validation_dependency and required-before-completion become blocks_completion. contract_dependency becomes parallel_ok when both requests carry the agreement (PNC-042), and hard otherwise. owner_reference and consumer_reference become soft. An edge that makes a request wait to start needs a cause of Plans/Planning_Wizard.md#PWIZ-156, and ordering.ordering_reason names it: the function and its file, which is an entry of its must-call list, the promise, which is an agreement both requests carry, the standing rule, or for write-conflict serialization the one file that cannot be divided, which is an old file or one the user asked for as one file. An edge that lets a request start and makes it wait only to complete names the check or the journey that needs the other one''s result. A shared file that the plan could have divided goes back to planning, unless another of these causes sets the order. Independent candidate review drops an edge whose reason names no cause of its kind or names a function the request does not call. A second file that the acceptor allows during the build (PNC-044) is put in order in the same way and never goes back to planning for that. Plan Compile may draft NodeSeed candidates as generated intermediate proposals with source PlanUnit coverage, objectives, surfaces, dependencies, capabilities, risks, tests, and sizing, but they are not runtime WorkNodes. A certified WorkNodeRequest has non-empty objective, source PlanUnits and acceptance units, bounded read/write/implementation surfaces, typed dependencies, authority, model/capability routing, test binding, repository currentness, evidence requirements, idempotency, cancellation, and no unsupported or placeholder
  content.'
gui_related: false
gui_classification_reason: Backend, planning, contract, governance, or workflow behavior rather than visual presentation.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "For each compile stage, its card identifies the bounded unit of work, algorithm, inputs and outputs, read and write authority, required parallelism, validators, currentness checks, retry and repair routes, terminal states and required evidence or receipts."
- "Before a mandatory parallel stage dispatches, its bounded worklist has at least the configured minimum of distinct non-parent read-only assignments, never fewer than two, each backed by its matching original assignment receipt. A wave has no completion receipt before it finishes, and its recorded completion receipt is the one actually issued for it."
- "Absent required parallel analysis or review—including after genuine assignments dispatch but before every required successful completion receipt arrives—the stage rejects certification and cannot certify on a single broad agent's self-report. It may reduce scope or block with a typed runtime-capability error."
- "Two requests change one file. With depends_on and parallel_ok alone they have no order and are refused, and they pass once the later one names the earlier one in required_before_start, whatever its dependency_type, where that file cannot be divided or another cause of PWIZ-156 sets the order. Without such a cause a file that can be divided goes back to planning."
- "A request that calls nothing of an earlier one and changes no promise of it, but waits to start for it because both would change one style sheet, goes back to planning, and the two become strands with a file each. A request that waits to start for the maker of a function it calls passes, and its ordering_reason names the function and its file. Wrong: both pass with the reason that one comes after the other."
- "The request of the member page starts beside those of the list and the form, names both with blocks_completion, and its ordering_reason names the journey that goes through all three. It passes. Wrong: candidate review drops the edge because the page calls none of their code. The same edge without the name of a check or a journey is dropped."
- "For a declared write conflict, Plan Compile distinguishes its serialization from an owner or consumer reference. A cycle made solely of references carrying no execution order does not by itself fail WorkGraph acyclicity."
- "A certified WorkNodeRequest carries a non-empty objective, source PlanUnits and acceptance units, typed dependencies, authority, test binding, idempotency and cancellation, with no unsupported or placeholder content. A draft NodeSeed candidate is neither dispatched nor executed as a runtime WorkNode."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: stale_or_forbidden_behavior
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Plan_To_Node_Compilation.md
- Plans/Contracts_V0.md
- Plans/Goal_Runtime_System.md
- Plans/Plan_Document_System.md
- Plans/Executor_Protocol.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0112
- pldg-20260618-001-prd-planning-wizard:atom-0113
- pldg-20260618-001-prd-planning-wizard:atom-0114
- pldg-20260618-001-prd-planning-wizard:atom-0115
- pldg-20260618-001-prd-planning-wizard:atom-0116
- pldg-20260618-001-prd-planning-wizard:atom-0117
- pldg-20260618-001-prd-planning-wizard:atom-0118
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/06-approve-build-plan-compile-worknodes.md#SRC-COMPILE
source_atom_ids:
- atom-0112
- atom-0113
- atom-0114
- atom-0115
- atom-0116
- atom-0117
- atom-0118
decision_refs:
- dec-0022
- dec-0023
- dec-0024
correction_refs:
- corr-0008
preserved_exact_tokens:
- stage card
- NodeSeed candidate
- WorkGraph
- WorkNodeRequest
- inputs
- outputs
- required parallelism
- terminal states
- minimum_parallel_assignments
- assignment receipt
- completion receipt
- parallelism_required
- runtime-capability blocker
- typed dependency
- build_dependency
- runtime_prerequisite
- write_conflict_serialization
- ordering_reason
- intermediate
- objective
- acceptance units
- test binding
negative_constraints:
- Do not accept agent self-report as proof that required parallel subagents were used.
- Do not silently degrade a mandatory parallel stage to one agent.
- Do not dispatch or execute a NodeSeed candidate.
owner_hints:
- Plans/Plan_To_Node_Compilation.md
- Plans/Contracts_V0.md
- Plans/Goal_Runtime_System.md
- Plans/Plan_Document_System.md
- Plans/Executor_Protocol.md
```

### PNC-017 - Compile Readiness Fixtures And No-Runtime-Artifact Boundary

```yaml
plan_unit_id: PNC-017
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: 'A context-aware incomplete-content validator runs at Planning Wizard approval, Plan Compile certification, and WorkNode completion across active Plans, compile artifacts, first-party code, tests, generated outputs, and delivery artifacts. Every material plan and compile claim must trace to an Approved PRD Pack, user planning answer, accepted Planning Amendment, repository fact, reference artifact, explicit system policy, or recorded assumption; unsupported invented claims are audit defects. Implementation readiness of the complete pipeline requires a clean-room fixture proving Approve And Build creates exactly one PlanCompileRun, executes mandatory parallel stages, certifies a complete WorkGraph and WorkNodeRequests, passes Executor intake/provisioning, creates WorkNodes, queues an entrypoint, and appears in Orchestrator. The GoalRun activation and Goal-completion checking obligations are retired by DL-478. The fixture suite covers duplicate PlanApproved delivery, restart during
  every activation step, greenfield Git, non-Git FileSafe, dirty repository, remote SSH, optional GitHub or PR, missing harness, testing override, plan revision during compile and execution, cancellation before and after mutation, missing parallel receipts, and a deliberately introduced incomplete item. Ledger-to-Plans compilation writes or updates canonical Plans and allowed PlanUnit indexes only in their proper phases; it does not start Plan Compile, create WorkNodes, launch GoalRuns, modify implementation code, or start an Orchestrator build.'
gui_related: false
gui_classification_reason: Backend, planning, contract, governance, or workflow behavior rather than visual presentation.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "Every material plan and compile claim traces to an Approved PRD Pack, a user planning answer, an accepted Planning Amendment, a repository fact, a reference artifact, an explicit system policy or a recorded assumption, and an invented claim with no source is an audit defect."
- "The clean-room fixture proves Approve And Build creates exactly one PlanCompileRun, executes the mandatory parallel stages, certifies a complete WorkGraph and WorkNodeRequests, passes Executor intake and provisioning, creates WorkNodes, queues an entrypoint and appears in Orchestrator."
- "Ledger-to-Plans compilation writes or updates canonical Plans and allowed PlanUnit indexes in their proper phases, and it does not start Plan Compile, create WorkNodes, launch GoalRuns, modify implementation code or start an Orchestrator build."
- "The fixture suite covers duplicate PlanApproved delivery, restart during every activation step, a dirty repository, missing parallel receipts, a deliberately introduced incomplete item, and cancellation before and after mutation."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: implementation_readiness
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Plan_To_Node_Compilation.md
- Plans/Planning_Wizard.md
- Plans/Executor_Protocol.md
- Plans/Progression_Gates.md
- Plans/Plan_Document_System.md
- Plans/Orchestrator_Page.md
- Plans/Automated_Testing_System.md
- Plans/bootstrap/Bootstrap_Planning_Workflow.md
- Plans/Planning_Ledger_System.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0137
- pldg-20260618-001-prd-planning-wizard:atom-0142
- pldg-20260618-001-prd-planning-wizard:atom-0145
- pldg-20260618-001-prd-planning-wizard:atom-0146
- pldg-20260618-001-prd-planning-wizard:atom-0168
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/07-audit-readiness-and-safety.md#SRC-AUDIT
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/09-bootstrap-prompts-and-transfer.md#SRC-PROMPTS
source_atom_ids:
- atom-0137
- atom-0142
- atom-0145
- atom-0146
- atom-0168
decision_refs:
- dec-0027
- dec-0028
- dec-0030
correction_refs: []
preserved_exact_tokens:
- Planning Wizard approval
- Plan Compile certification
- WorkNode completion
- traceability
- unsupported claim
- clean-room fixture
- exactly one PlanCompileRun
- entrypoint queued
- duplicate PlanApproved
- dirty repository
- missing parallel receipts
- deliberately introduced incomplete item
- ledger-to-Plans
- not runtime
negative_constraints:
- Do not certify invented planning details with no source or explicit assumption.
- Do not confuse the bootstrap compile Goal with the finished-product Approve And Build runtime.
owner_hints:
- Plans/Planning_Wizard.md
- Plans/Plan_To_Node_Compilation.md
- Plans/Executor_Protocol.md
- Plans/Progression_Gates.md
- Plans/Plan_Document_System.md
- Plans/Orchestrator_Page.md
- Plans/Automated_Testing_System.md
- Plans/bootstrap/Bootstrap_Planning_Workflow.md
- Plans/Planning_Ledger_System.md
```

### PNC-018 - Runtime Contract Packet And Readiness Gate

```yaml
plan_unit_id: PNC-018
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: 'Implementation readiness for PRD Builder, Planning Wizard, Plan Compile, WorkNodeRequest, Executor activation, and Orchestrator launch depends on the strict runtime contract packet in Plans/prd_planning_runtime_contracts.json plus the shared handoff schema in Plans/plans_to_code_handoff.schema.json. The runtime contract packet instantiates stage-specific Plan Compile cards, Native Ledger Service operations, discriminated ProjectContextSnapshot variants, PRD source projection and extraction records, Planning topic-map operations, WorkNodeRecord and attempt records, activation state/outbox records, visible testing records, typed UI command contracts, clean-room positive and negative scenarios, and retired Chain Wizard search exclusions. The standard run-gates include scripts/pm-prd-planning-runtime-validate.py so unresolved local schema refs, generic stage algorithms, impossible terminal success records, empty valid WorkGraphs, zero-request certified compiles, false-integrity activation, no-evidence visible test passes, and current-name-as-legacy tautologies cannot be used as certification evidence. node_compile_hint.create_worknodes=false in bootstrap PlanUnits means no WorkNodes are emitted during planning/governance compiles; it does not exclude accepted product requirements from later native Plan Compile once runtime enablement evidence, strict contracts, and executor intake are available.'
gui_related: false
gui_classification_reason: Runtime/schema/validator contract, not visual presentation.
depends_on: [PNC-013, PNC-014, PNC-016, PNC-017, PLS-015]
unblocks: [EP-104, EP-105, GRS-031, UCC-098]
acceptance_criteria:
- Plans/prd_planning_runtime_contracts.json validates against Plans/prd_planning_runtime_contracts.schema.json.
- WorkNodeRequest carries source PlanUnit and acceptance-unit refs plus direct acceptance, validator, test, model, authority, capability, ordering, and evidence fields.
- Valid WorkGraph and certified compile states require non-empty nodes, entrypoints, WorkNodeRequests, evidence, and closure receipts.
- Retired Chain Wizard docs are excluded from active product/runtime search or treated only as compatibility/source-lineage evidence.
validation_surfaces:
- python3 scripts/pm-plans-verify.py validate-prd-planning-runtime-contracts
- python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
- python3 scripts/pm-plans-verify.py run-gates
risk_class: implementation_readiness
reasoning_tier: high
context_scope: prd_planning_runtime_contracts
implementation_surfaces:
- Plans/Plan_To_Node_Compilation.md
- Plans/plans_to_code_handoff.schema.json
- Plans/prd_planning_runtime_contracts.json
- Plans/prd_planning_runtime_contracts.schema.json
- scripts/pm-prd-planning-runtime-validate.py
- scripts/pm-plans-verify.py
node_compile_hint:
  mode: runtime_contract_readiness_gate
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Plan_To_Node_Compilation.md#PNC-013
- Plans/Plan_To_Node_Compilation.md#PNC-016
- Plans/Plan_To_Node_Compilation.md#PNC-017
- external_report:PRD_Planning_Runtime_Second_Sweep/IR-002
- external_report:PRD_Planning_Runtime_Second_Sweep/IR-003
- external_report:PRD_Planning_Runtime_Second_Sweep/IR-005
- external_report:PRD_Planning_Runtime_Second_Sweep/IR-006
- external_report:PRD_Planning_Runtime_Second_Sweep/IR-017
preserved_exact_tokens:
- stage cards
- ProjectContextSnapshot
- WorkNodeRequest
- WorkNodeRecord
- activation_pending
- BuildStarted
- zero-incomplete
- clean-room fixture
- node_compile_hint
negative_constraints:
- Do not mark runtime readiness from file presence or JSON parse alone.
- Do not treat create_worknodes:false as a product requirement exclusion.
- Do not use legacy Chain Wizard PlanUnits as active product search authority.
owner_hints:
- Plans/Plan_To_Node_Compilation.md
- Plans/Contracts_V0.md
- Plans/Executor_Protocol.md
- Plans/Planning_Ledger_System.md
- Plans/UI_Command_Catalog.md
```

### PNC-019 - Static Scenario Boundary And Executable Certification Requirement

```yaml
plan_unit_id: PNC-019
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: 'The clean-room positive and negative scenarios in Plans/prd_planning_runtime_contracts.json are contract fixtures and certification targets, not proof that Approve And Build, Plan Compile, Executor intake, activation, Orchestrator projection, testing, or source-control behavior has executed. Runtime readiness after explicit enablement requires an executable certification harness that drives the full lifecycle from immutable ApprovedPlanPack and PlanApproved through currentness preflight, mandatory parallel stage execution, WorkGraph and WorkNodeRequest certification, Executor intake, atomic activation, queued entrypoint, visible Orchestrator projection, testing evidence, cancellation/restart cases, and negative-case rejection. Static JSON parse, required-file existence, schema validation, and contract-scenario presence are necessary preconditions only; they cannot by themselves mark the native pipeline ready. The node-readiness report must remain blocked until either runtime is intentionally disabled or the executable certification harness has passed and recorded evidence for the enabled runtime boundary.'
gui_related: false
gui_classification_reason: Certification harness and readiness gates are runtime/governance contracts, not visual presentation.
depends_on: [PNC-017, PNC-018, PWIZ-014]
unblocks: []
acceptance_criteria:
- Contract scenarios are labeled as static certification targets rather than executable proof.
- Native runtime readiness requires executable lifecycle evidence once runtime launch is enabled.
- File presence, JSON parse, and schema validation alone cannot certify Approve And Build or Plan Compile implementation readiness.
- Negative scenarios must be executed by the harness after enablement, not merely listed in the contract packet.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-plans-verify.py validate-prd-planning-runtime-contracts
risk_class: static_fixture_false_certification
reasoning_tier: high
context_scope: executable_runtime_certification_boundary
implementation_surfaces:
- Plans/Plan_To_Node_Compilation.md
- Plans/prd_planning_runtime_contracts.json
- Plans/prd_planning_runtime_contracts.schema.json
- Plans/Executor_Protocol.md
- Plans/Goal_Runtime_System.md
- Plans/Automated_Testing_System.md
node_compile_hint:
  mode: executable_certification_required_after_enablement
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- external_report:PRD_Planning_Runtime_Second_Sweep/static_fixture_gap
- external_report:PRD_Planning_Runtime_Second_Sweep/runtime_readiness_false_positive_gap
preserved_exact_tokens:
- clean-room fixture
- executable end-to-end tests
- Approve And Build
- PlanCompileRun
- Executor intake
- atomic activation
- Orchestrator projection
- runtime readiness
negative_constraints:
- Do not treat static JSON fixtures as executable lifecycle tests.
- Do not mark native runtime ready from required files existing or parsing.
- Do not certify implementation readiness before an executable harness proves the lifecycle after runtime enablement.
owner_hints:
- Plans/Plan_To_Node_Compilation.md
- Plans/Executor_Protocol.md
- Plans/Goal_Runtime_System.md
- Plans/Automated_Testing_System.md
```

## Ledger Compile Addendum - pldg-20260622-001-fff

### PNC-020 - Discovery WorkNode Intake Future Boundary

```yaml
plan_unit_id: PNC-020
unit_type: constraint
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  WorkNode and Plan-to-Node discovery references are future_boundary_only. They may provide a backlink and future conformance expectation for Plans/Plan_To_Node_Compilation.md, but they are excluded from current runtime conformance proof and compile readiness. This compile creates no WorkNodes, NodeSeeds, executable queues, final node manifests, runtime launches, implementation files, or production build tasks. Future compiler work must preserve exact verification requirements inherited from source PlanUnits before any runtime enablement.
gui_related: false
gui_classification_reason: This is a Plan-to-Node compiler boundary and execution-artifact constraint.
depends_on: [PNC-001, PNC-004, T-161, OSI-429]
unblocks: [ATS-011]
acceptance_criteria:
  - WorkNode discovery references are future conformance expectations only.
  - Node-readiness/index outputs do not create WorkNodes, NodeSeeds, queues, manifests, launches, implementation files, or build tasks.
  - Runtime conformance proof is not required for the disabled future compiler boundary.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Plans/.plan_index/node_readiness_report.json
risk_class: execution_boundary
reasoning_tier: standard
context_scope: plan_to_node_future_boundary
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/.plan_index/node_readiness_report.json]
node_compile_hint: {mode: future_boundary_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260622-001-fff:atom-0027
  - pldg-20260622-001-fff:atom-0030
  - pldg-20260622-001-fff:atom-0037
  - pldg-20260622-001-fff:atom-0043
  - pldg-20260622-001-fff:atom-0058
  - pldg-20260622-001-fff:atom-0059
  - pldg-20260622-001-fff:atom-0092
  - pldg-20260622-001-fff:atom-0094
  - pldg-20260622-001-fff:state/consumer_conformance_matrix.json#worknode_intake_future_contract
source_atom_ids: [atom-0027, atom-0030, atom-0037, atom-0043, atom-0058, atom-0059, atom-0092, atom-0094]
preserved_exact_tokens: ["future_boundary_only", "WorkNode", "Plan-to-Node", "excluded from current runtime conformance proof", "No WorkNodes", "NodeSeeds", "executable queues", "final node manifests", "runtime launches"]
negative_constraints:
  - Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, runtime launches, implementation files, or production build tasks.
  - Do not treat future WorkNode intake rows as current runtime readiness or creation permission.
owner_hints: [Plans/Plan_To_Node_Compilation.md]
```


## Compile receipt timing and original dispatch evidence - 2026-09-13

### PNC-024 - Truthful Compile Worklist Receipt Timing

```yaml
plan_unit_id: PNC-024
unit_type: schema_contract
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  Compile worklists persist only the original assignment and completion receipts actually
  issued at their current lifecycle point. Draft and ready may precede assignment; running
  mandatory parallel work requires the configured minimum distinct non-parent assignments
  and authentic matching assignment receipts before dispatch, at least two. Completion is
  never fabricated before a wave finishes. Completion and certification retain all existing
  required successful receipt, evidence, coverage, currentness and original source checks.
  The adjacent lifecycle and recovery rules are mandatory semantic obligations; a schema
  cardinality lower bound alone cannot prove dispatch or complete coverage.
gui_related: false
gui_classification_reason: Defines compiler source custody, receipt timing and dispatch predicates without a visual surface.
depends_on: [PNC-010, PNC-014, PNC-015, PNC-016, PNC-019, PNC-021, DL-045]
unblocks: []
acceptance_criteria:
  - Draft and ready can retain empty receipt lists and no waves before any original assignment; incremental preparation retains only actual issued receipts.
  - Every persisted wave retains its original typed assignment receipt, and both receipt lists equal the actual receipts belonging to the exact persisted waves.
  - Before dispatch and while running mandatory parallel work, the configured minimum distinct non-parent assignments, at least two, and matching authentic assignment receipts are required.
  - Serial running retains its existing schema behavior; the exact ten broad stages, sixteen stage names and required minimum parallelism remain unchanged.
  - A wave that has not completed needs no completion receipt; completed waves retain the existing complete receipt and durable evidence requirements.
  - Complete worklists and stage or compile certification require all required successful completions, full parallel coverage and original assignment, source and attempt identity.
  - Blocked or cancelled worklists preserve already issued receipts and actual dispatch history; original controller custody distinguishes before-dispatch and after-dispatch cases.
  - Missing, failed, duplicate, foreign, mismatched or stale required evidence never authorizes certification, and required parallel work cannot fall back to one broad parent agent.
  - Existing validator discrepancies remain visible and confer no bypass, lifecycle certification, runtime enablement or readiness clearance.
validation_surfaces:
  - Plans/plans_to_code_handoff.schema.json
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: fabricated_or_premature_compile_receipt
reasoning_tier: high
context_scope: original_compile_receipt_lifecycle
implementation_surfaces:
  - Plans/Plan_To_Node_Compilation.md
  - Plans/plans_to_code_handoff.schema.json
node_compile_hint:
  mode: source_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
  - Plans/Decision_Log.md#DL-039
  - Plans/Decision_Log.md#DL-045
  - Plans/Plan_To_Node_Compilation.md#PNC-010
  - Plans/Plan_To_Node_Compilation.md#PNC-016
  - reports/event-authority-20260911/step-08-compile-receipt-timing-validation.md
source_atom_ids: []
preserved_exact_tokens: [draft, ready, running, blocked, complete, cancelled, parallelism_required, minimum_parallel_assignments, assignment_receipt_refs, completion_receipt_refs]
negative_constraints:
  - Do not create placeholder receipts, predict their identities or borrow receipts from another wave, stage, attempt or invocation.
  - Do not treat schema checks or retained source contracts as actual dispatch, native installation, completion, certification or governance seal evidence.
  - Do not create WorkNodes, NodeSeeds, GoalRuns, executable queues, runtime launches or production build tasks through this source correction.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Executor_Protocol.md, Plans/Goal_Runtime_System.md]
```

Draft and ready worklists may have empty assignment and completion receipt lists and no assigned waves. Partially prepared assignments retain only authentic issued receipts. Every persisted wave has its original typed assignment receipt. Receipt lists identify exactly the actual receipts belonging to those persisted waves, preserving original null/presence and parent-only write authority.

Before dispatching a mandatory parallel stage, the controller must possess its configured minimum distinct non-parent assignments, at least two, and their authentic matching assignment receipts. Running requires the same proof. Ready alone does not authorize dispatch. A shortage uses the existing typed block or reduce-scope route. No completion receipt is required for an assignment whose execution has not completed. As results arrive, actual completion receipts and durable evidence join the original assignment identity. Complete worklists and stage or compile certification require every required successful completion, full required parallel coverage, current original source and attempt identity, and existing audit closure. A single arbitrary receipt-list entry cannot establish that coverage.

Blocked or cancelled status does not erase issued receipts or past dispatch obligations. Before-dispatch blocked or cancelled worklists may truthfully have no waves; after dispatch they retain original assignment proof and every completion already received. Recovery uses actual original controller and dispatch custody to distinguish those cases. A status label proves neither historical dispatch nor completion. Failed, foreign, duplicate, stale or mismatched receipts cannot satisfy required successful completion. The sixteen-stage algorithm, mandatory broad-stage parallelism, disabled bootstrap/v1 launch flags, distinct native-runtime enablement, and Executor and Goal Runtime certification boundaries remain unchanged.

The authoritative schema correction is limited to `compile_parallelism_policy` and `compile_worklist` in `Plans/plans_to_code_handoff.schema.json`. Required receipt fields and list types remain. The unconditional nonempty receipt-list predicates are removed from the reusable policy and its broad-stage duplicate; a running or complete worklist with `parallelism_required=true` retains a nonempty assignment list and at least one assigned wave. These structural lower bounds do not replace the configured minimum, distinct original identities, actual dispatch proof or complete successful coverage above. The original complete-worklist condition and entire wave, assignment-receipt and completion-receipt contracts are preserved.

The existing semantic predicate in `scripts/pm-prd-planning-runtime-validate.py` still requires the configured non-parent wave count whenever parallelism is required, including draft and ready before assignment. This is an unresolved validator discrepancy with the truthful pre-assignment contract. Its source-established limitation is not an executed lifecycle result. The current Event Authority task permits no validator edit beyond its already completed Step 3 holding-bucket change; this correction supplies no bypass or green gate claim. A later separately authorized validator correction must preserve exact receipt-set equality, dispatch minimum, original joins and completed-worklist checks. Operational consumers must report this limitation and prove original dispatch and completion custody before authorizing either action.

Compile worklist status state machine (added 2026-11-29). The closed status set is the `compile_worklist.status` enum, draft, ready, running, blocked, complete and cancelled. The rules above state these transitions, and no other; the table therefore states no exit from `cancelled`, and whether it has one is the open question below rather than a settled rule.

| From | To | Trigger | What the transition keeps |
| --- | --- | --- | --- |
| draft | ready | the worklist's items, parallelism policy and source plan index hash are prepared and current | no wave and no receipt is required yet; both receipt lists may stay empty |
| draft, ready | blocked | a pre-dispatch typed block or reduce-scope route: `blocked_route.route_kind` record_blocker, regenerate_worklist, pause_for_repair, request_parent_adjudication or critical_block | every wave and every receipt already issued, kept: PNC-024 permits preparation before dispatch and requires a worklist to retain each authentic assignment and completion receipt it actually issued, so both receipt lists may stay empty only before the first assignment; `blocked_route.target_stage` names the stage the route returns to and is null for the terminal route kinds request_parent_adjudication and critical_block |
| ready | running | dispatch | where `parallelism_required` is true, the configured minimum distinct non-parent assignments, at least two, and their authentic matching assignment receipts; ready alone authorizes nothing |
| running | blocked | a required parallel assignment shortage, or a failed, foreign, duplicate, stale or mismatched required receipt | every issued assignment receipt and every completion already received |
| blocked | running | resume through `blocked_route.resume_ref` (`cmd.plan_compile.resume`) under the original controller and dispatch custody, for a `blocked_route.route_kind` other than request_parent_adjudication and critical_block (for regenerate_worklist, subject to the open question below), and only with the dispatch proof the parallelism paragraph above requires and `Plans/plans_to_code_handoff.schema.json` types, stated here by reference and not restated: entering `running` is the dispatch, so the `ready` row's proof applies unchanged and a pre-dispatch blocked worklist cannot reach `running` without it | the route's original reason and every retained receipt, with the before-dispatch and after-dispatch cases kept apart |
| running | complete | every required successful completion, full required parallel coverage, current original source and attempt identity, and audit closure | the schema's complete branch: a nonempty wave list and nonempty completion receipts |
| draft, ready, running, blocked | cancelled | cancellation, or restart reconciliation of an uncommitted worklist | every issued receipt and the actual dispatch history; a before-dispatch worklist may truthfully have no waves |

Complete is this worklist's terminal status: no rule above returns it to another status, and a source change that needs recompile reaches the successor pack through PNC-015's PlanDiffImpactReport (Plans/Executor_Protocol.md#EP-102) rather than reopening a completed worklist. `cancelled`'s finality is not settled by the rules above, which is why the table states no exit from it and the open question below carries it.

Open question for this owner, stated nowhere above: whether a cancelled worklist, or one blocked on the terminal route kinds request_parent_adjudication or critical_block, can return to running or is likewise replaced by a successor worklist under a new compile_id, and whether a blocked worklist that gains its missing required receipts reaches complete through the resume route or straight from blocked, keeping every guard the table's running-to-complete row already states unchanged; and what regenerate_worklist regenerates before its resume (the schema gives it a target_stage, as it does record_blocker and pause_for_repair), this worklist's items or a successor worklist. This repair states no transition for those pairs and no regeneration effect.

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md#PNC-010, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-016, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-019, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-021, ContractName:Plans/plans_to_code_handoff.schema.json, ContractName:Plans/Decision_Log.md#DL-039, ContractName:Plans/Decision_Log.md#DL-045

### PNC-025 - Original complete native compiler custody and recovery

PNC-025 defines original native compiler checkpoint, artifact and certification custody through `Plans/workflow_activation_contracts/schemas/operational-custody.v2.schema.json`. `native_plan_compile_checkpoint` is an immutable genuine compiler-controller checkpoint, selected by the real compile identity’s current `native_plan_compile_head`. It contains the entire existing 23-field native_runtime plan_compile_run plus all additional complete operational bodies defined by CompilerCheckpoint. The bootstrap-only existing plan_compile_run row and design-only compiler_wave_contract retain their original disabled/runtime and policy contracts; they cannot store, impersonate or enable this native route.

#### Complete state and original input custody

The full checkpoint retains run stage/current state, cursor, last-green hashes, blockers, next required stage, resume command/action, receipts and every complete compile-wave contract. It additionally retains all original full stage_cards, worklists, source_hashes, currentness_checks, repairs, repair_attempt_receipts, audit_cycles, verification_receipts, repair_receipt_sources, retry_records, cancellation, supersession, next_action, artifact_sources, compile_receipt_sources and other_required_receipt_sources. Approved pack, PlanUnit index, acceptance index, approved project context, testing policy and final audit/closure remain complete original source bindings with actual readers and exact bytes. Their hashes are not replacement bodies and cannot reconstruct an unavailable original input from the current repository.

`compiler-field-map.json` is the exact PNC-015 field coverage map. Stage cards cover the same sixteen-stage registry. Bounded worklists preserve every item/source hash, original assignment identity, read/write/forbidden scope, parent-only writeback, parallelism policy, full assignment and completion receipts, and original source/evidence. Where stage cards, worklists and run.compile_wave_contracts describe the same actual contract, their entire values agree. Counts, IDs or receipt refs alone cannot replace these complete bodies. Parent review and original writeback remain required; a subagent proposal or schema-valid native artifact does not certify itself.

CurrentnessCheck preserves original check identity, complete expected/observed source digest, source schema/owner/codec, result status, full reason, occurrence and evidence. Unavailable observed source is not current. Saved original observations describe what the owner actually checked then and do not waive current source revalidation. CompilerRetry retains the exact canonical compile_wave_retry_route, original assignment/attempt identity, actual result/receipt and retry count. No stored command string is executed by recovery.

CompilerCancellation preserves its authentic original source/operation, exact last committed stage, every unfinished assignment and all earlier genuine effects; it creates no Goal for genuine pre-Goal compilation. CompilerSupersession preserves both actual approved-pack identities and the original PlanDiffImpactReport’s exact lane dispositions, reasons and dependency/write-surface proofs, without a new plan_compile_run state. An unsupported original state is unavailable for this profile until its actual owner defines the mapping; it is never trimmed. NextAction preserves the full original bounded route/action/input references and exact next_required_stage/resume_command_or_action; terminal absence is null only when the genuine controller has no next action.

CompilerCheckpoint.final_audit_closure_source is the complete earlier ApprovedPlanPack final audit/closure input available at compiler birth. It is not the future final_compile_audit_repair output. Later actual compiler audits, repairs, Auditor verification and completion receipts retain their own complete checkpoint fields and appear only after original issuance. No hash edge is allowed from an earlier input to the future receipt or checkpoint that needs that input.

#### Original artifacts, certification and commit

`owner.plan_compile.native.publish_state_input.v1` is the original state-output boundary. `/record/value/run` is exactly the whole original native compile input consumed by activation; the additional checkpoint state is neither squeezed into that run nor replaced by its compact live capture. The genuine checkpoint and original capture/origin participate in that actual state publication. `owner.plan_compile.native.publish_artifact.v1` issues only the complete original typed node_seed_candidate, node_seed_review, workgraph_draft or worknode_request through CompilerArtifactValue and its full record/wrapper. Every acceptance, dependency, order, risk, gui_related, context, test, authority, model-routing and source-control field remains. This source definition creates no artifact instance or WorkNode.

`owner.plan_compile.native.publish_certification_input.v1` issues the complete seven-field plan_compile_receipt, including summary, evidence and entire handoff, in its actual original certification operation. It binds the genuine earlier input checkpoint, certified graph and every original request source. `owner.workflow.compile.issue_graph.v1` and `owner.workflow.compile.issue_request.v1` must independently establish that these graph/requests are the actual accepted outputs of that certification. Any schema-valid lookalike, copied receipt, foreign output or missing whole certificate refuses source issuance.

The certificate’s compiler_checkpoint selects the real earlier checkpoint. A subsequent checkpoint may reference the newly issued certificate, but the certificate never hashes a future checkpoint that itself hashes the certificate. The actual owner may reserve an original receipt identity before publication; that reserved ID is not a previously issued receipt or authorization. Whole original certificate/source/capture/activation-origin participants preserve their actual native transaction and acyclic dependency order.

CompilerCommitInput/CompilerCommitResult bind the existing state publication to the lower original `owner.plan_compile.native.publish_artifact.v1`, `owner.plan_compile.native.advance_head.v1` and `owner.storage.activation_operational_custody.publish.v1` participants. The complete new checkpoint, current head, origins and every newly issued artifact/receipt participant commit together or none of those new effects do. Expected head/value/origin is null only at proven fresh native compiler birth under the actual owner/root exclusion fence; restored loss or an empty scan is not that proof. Head generation starts at zero only at genuine birth and advances once per real checkpoint commit; checkpoint output_revision starts at one and advances once. Immutable new keys must be genuinely absent. Current-head CAS compares its entire outer value, genuine origin, owner/epoch and actual generation.

Checkpoint prior_checkpoint selects its genuine predecessor. The checkpoint origin’s prior_physical_sha256 commits that prior logical checkpoint, while the head origin commits the prior whole head; neither is an absent-key proof for the new immutable checkpoint. Other immutable receipt/artifact births have null prior only where their exact original revision contract declares no predecessor. No older native state receives a synthesized former origin. A restored head cannot regress a newer generation or erase actual terminal cancellation/supersession truth.

#### Original reads and truthful restart

`owner.native_plan_compile_checkpoint.read_original.v1` retains the complete CompilerReadRequest/CompilerReadResult and returns the complete original run plus operational checkpoint and source/origin, or exact unavailable. `owner.native_plan_compile_certification_receipt.read_original.v1` retains the whole CertificationReadRequest/CertificationReadResult and original certification body/origin. Both use the independently authenticated role/operation/request/capture and current disclosure/source guards, not a selector-only lookup.

This unit explicitly defines `owner.native_plan_compile_checkpoint.read_recovery.v1` with the whole CompilerRecoveryRequest/CompilerRecoveryResult and `owner.native_plan_compile_artifact.read_original.v1` with the whole CompilerArtifactReadRequest/CompilerArtifactReadResult. These newly named internal technical owner entries close the previously unnamed complete signatures; they do not add public commands, alter ordinary CompilerReadRequest/Result, claim an installed runtime endpoint or introduce a caller discriminator. Each is bound to its native original compiler/Storage authority and enforces its own full entry/final predicates.

Compiler recovery returns the genuine current full head/checkpoint, every required original artifact and compile receipt with authentic origins. Every referenced source, approval, repair/audit/verification/test/source-control/request/model dependency required by the saved next action must also be obtained through its actual full original owner interface. Inline repair, Auditor and verification bodies remain the entire genuinely received canonical values, not flattened findings. A historical immutable checkpoint can be disclosed under current permission; it is not automatically resumable and cannot supersede later state. Any missing or conflicting dependency is reported as unavailable and keeps dependent mutation fenced. No replacement comes from current Plans, UI, event payloads, sibling receipts, a fresh test/compile/model invocation or a reconstructed source hash.

Recovery never interprets resume_command_or_action or NextAction as sufficient execution permission. Original enabled-runtime, current source/approval/host/project/repository/worktree, owner, Stop/cancellation and permission checks precede any resumed effect. The complete BRS-024 recovery closure and SP-308 policy/deletion/tombstone rules also remain mandatory. Restoring source custody does not recreate a native lease or ownership capability.

#### Truthful receipt timing and current source admission

PNC-024 remains exact: draft/ready may have no assigned waves and empty receipt lists before genuine assignment; incremental preparation stores only actually issued receipts. Before dispatch and while running mandatory parallel work, require the configured minimum distinct non-parent assignments, at least two, their authentic matching assignment receipts and unchanged parent authority. Persisted waves retain their whole original typed assignment receipt. A wave that has not completed has no manufactured completion receipt; complete worklists, stages and compile certification require every actual required successful completion, source/attempt identity, evidence and full coverage. Serial-running behavior, all sixteen stages, ten broad stages, blocked/cancelled prior dispatch and existing receipt rules remain unchanged.

The known pinned semantic validator discrepancy that demands minimum non-parent assignments for pre-assignment draft/ready remains a separate unproved implementation mismatch; this owner contract supplies no bypass or validator-support claim. Original child-source emptiness follows GRS-075 at every current issue/certification/current-writer replay boundary. A supplied empty array cannot override a nonempty, unknown, stale or missing actual original child graph. Whole RequiredSet/CompletionRequirementSource are consumed at their genuine lifecycle point and never fabricated early.

Every independently callable original issuer, capture participant, head/artifact writer, Storage publisher, live/current/durable/retained reader, recovery reader and replay responder must enforce both native boundaries itself. Before its first returning helper it authenticates the complete actual operation, registered owner and epoch, native Storage/root/backend identity, whole original source values and beforeimages, current permissions, effective Stop/cancellation, writer/registration generations, deletion/tombstone/hold and coherent recovery state. It independently derives every complete permissible candidate and return from those sources. Caller-selected method, schema, family, codec, source mode, operation ID, owner string or serialized lease cannot establish that authority.

After all returning parsers, builders, codecs, copies, resolvers, validators, comparison helpers and currentness reads, the same original participant independently rechecks the whole authentic source/preimage set, actual native fences and entire candidate. A publisher checks its complete pending transaction union, including preserved/unrelated members; the outer joint publisher independently checks the complete joined union as well. One final pure predicate has no returning helper, asynchronous callback, logger or mutable gap before that participant’s commit or passive disclosure. A lower entry never inherits authority merely because its caller checked. Whole original readback with its own independent final predicate precedes dependent release. A later refusal preserves every genuine prior effect and never repairs a missing source by replaying its producer.

This unit establishes a canonical source contract and the required original-owner placements. Native installation and capability authentication, original source execution, all-writer exclusion, exact codec execution, redb atomicity/fsync/crash behavior, retained/current replay and coherent backup/restore remain NOT_RUN. Schema/source checks do not establish those properties. No WorkNode, NodeSeed, executable queue, runtime launch, PNC-019 enablement, readiness admission, event-depth pass, Step 9 campaign result, global D05 closure or governance seal follows from this adoption.

```yaml
plan_unit_id: PNC-025
unit_type: schema_contract
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: Original complete native compiler custody and recovery. The immutable original checkpoint and current
  head preserve the complete native compiler run, full operational state, exact next action and every required original
  source/artifact/receipt.
gui_related: false
gui_classification_reason: Defines original source, owner, storage and verification semantics without a visual surface.
split_recommended: false
depends_on:
- PNC-015
- PNC-019
- PNC-024
- CV-349
- SP-308
unblocks: []
acceptance_criteria:
- The immutable original checkpoint and current head preserve the complete native compiler run, full operational
  state, exact next action and every required original source/artifact/receipt.
- State, artifact, head and Storage owners jointly commit whole candidates and origins with original predecessor
  semantics and exact current-head CAS.
- Certification binds the genuine earlier input checkpoint and complete actual graph/request outputs without a cyclic
  future-checkpoint dependency.
- Original recovery and artifact readers use their full named technical signatures and require original dependency
  closure plus current admission before resumed effects.
- PNC-024 truthful assignment/completion timing and the existing validator discrepancy remain explicit; no fabricated
  receipts or runtime enablement follows.
validation_surfaces:
- Plans/workflow_activation_contracts/schemas/operational-custody.v2.schema.json
- Plans/workflow_activation_contracts/compiler-field-map.json
- Plans/workflow_activation_contracts/methods.json
- Plans/plans_to_code_handoff.schema.json
- Plans/Backup_Restore_System.md#BRS-024
risk_class: workflow_activation_original_source_or_lifetime_drift
reasoning_tier: high
context_scope: pnc_025_activation_original_custody
implementation_surfaces:
- Plans/Plan_To_Node_Compilation.md
node_compile_hint:
  mode: owner_contract_only
  create_worknodes: false
  create_nodeseeds: false
  runtime_enabled: false
source_lineage:
- Plans/Decision_Log.md#DL-039
- Plans/Decision_Log.md#DL-045
- Plans/Decision_Log.md#DL-047
- Plans/workflow_activation_contracts/methods.json
- Plans/workflow_activation_contracts/physical-families.json
source_atom_ids: []
negative_constraints:
- No public command, event or Goal lifecycle expansion and no fabricated original source or receipt.
- No full historical mutable-body archive, new retention policy, native field redaction, numeric coercion or automatic
  deployed migration.
- No WorkNode/NodeSeed/runtime/readiness/global event-depth or governance claim from source adoption.
```

ContractRef: ContractName:Plans/workflow_activation_contracts/schemas/operational-custody.v2.schema.json, ContractName:Plans/workflow_activation_contracts/compiler-field-map.json, ContractName:Plans/workflow_activation_contracts/methods.json, ContractName:Plans/plans_to_code_handoff.schema.json, ContractName:Plans/Backup_Restore_System.md#BRS-024

## PERF-001 Named Plan join consumer (2026-09-27)

PlanCompile is a Named Plan consumer through the single NPLAN-006 owner-join contract, not
through a duplicated Plan state machine. Every PlanCompileRun, NodeSeed candidate draft,
WorkGraph draft, and WorkNodeRequest carries the explicit immutable `project_id` plus
`named_plan_id` parent edge it was resolved under, with exact child ref, kind, revision, and
currentness hash; compile scope selection filters by that resolved Plan identity, and a
wrong-Plan same-Project, wrong-Project, stale revision or hash, orphan, kind mismatch, or
focus-only join fails certification closed instead of compiling under an assumed Plan.

The join proves lineage only: compile stage semantics, candidate review, graph/request
certification, Executor intake, activation, and the design-only versus runtime-enabled
boundaries stay owned here and by their existing owners. Compile scope admission is mutate
intent and requires a current-edge accept; a historical edge authorizes read inspection only.
This section adds no lifecycle, no commands, no storage keys, no events, and no handlers, and
it changes no PNC-019 certification or buildability gate.

ContractRef: ContractName:Plans/Named_Plan_System.md#NPLAN-006, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-010

### PNC-026 - PlanCompile Parent Edge Through Single Owner-Join Contract

```yaml
plan_unit_id: PNC-026
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  Every PlanCompileRun, NodeSeed candidate draft, WorkGraph draft, and WorkNodeRequest carries an explicit
  immutable project_id plus named_plan_id parent edge resolved through the single NPLAN-006 owner-join
  contract against the actual owner record and aggregate edges; scope selection filters by resolved Plan
  identity and any rejected join fails certification closed. The join proves lineage only and changes no
  compile, intake, activation, certification, or buildability boundary. An AssistantDeepPlanUnitBundle
  under PDS-021/023 is outside this product PlanCompile input family and may be application-owned without
  project_id/named_plan_id. It maps directly to Assistant To-Dos and never creates NodeSeeds/WorkNodes;
  this exclusion does not relax any real Project PlanCompile parent join.
gui_related: false
gui_classification_reason: Parent-edge lineage for compile artifacts is a compiler identity contract, not visual presentation.
depends_on: [PNC-010, NPLAN-006]
unblocks: []
acceptance_criteria:
  - Compile artifacts carry explicit project_id plus named_plan_id with exact child ref, kind, revision, and hash.
  - Scope selection admits only artifacts whose join resolves accepted under the resolved Plan identity.
  - Wrong-Plan, stale, orphan, kind-mismatch, and focus-only joins fail certification closed.
  - No Plan state machine, lifecycle, command, storage key, event, or handler is duplicated here.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 -m unittest tests.test_named_plan_semantics
risk_class: plancompile_plan_lineage_drift
reasoning_tier: high
context_scope: plancompile_named_plan_join
implementation_surfaces:
  - Plans/Plan_To_Node_Compilation.md
  - Plans/Named_Plan_System.md
node_compile_hint:
  mode: plancompile_named_plan_join_consumer
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "packet:PM_Full_Thread_Performance_Plans_PMConcept_Implementation_Packet_2026-08-08#PERF-001"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "PlanCompileRun"
  - "named_plan_id"
  - "project_id"
negative_constraints:
  - Do not compile under an assumed or focused Plan without a resolved join.
  - Do not duplicate Plan lifecycle or child state machines for compile lineage.
  - Do not admit compile scope on a historical-edge join; admission requires a current-edge accept.
  - Do not change PNC-019 certification or buildability gates through this lineage.
owner_hints:
  - Plans/Plan_To_Node_Compilation.md
  - Plans/Named_Plan_System.md
```

## Command payload definitions (DL-333, 2026-11-05)

### PNC-037 - Plan Compile Command Payload Definitions

```yaml
plan_unit_id: PNC-037
unit_type: command_contract
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  Typed payload definitions for the nine cmd.plan_compile.* commands that UI_Command_Catalog UCC-098
  registers and UCC-230 routes to this doc (DL-333). Each command's field list is the runtime
  contract row keyed by its catalog id in Plans/prd_planning_runtime_contracts.json
  ui_command_contracts (DL-333 coordinator resolution 1); that file's former ids are recorded
  compatibility aliases, and the catalog row's payload summary column is history. The run identity is
  the PlanCompileRun compile_id the state record names (PNC-010 state machine), and
  cmd.plan_compile.open_build takes the PlanCompileRun identity the catalog names
  (plan_compile_run_id), not a goal run id (DL-333 resolution 1). The runtime contract's owner
  disabled states map to the overlay's closed codes through UCC-230 owner_state_code_map. The
  definitions block below gives each command its args, owner result and narrowed error and
  disabled-reason codes in pm.command_payload_definitions.v1. The catalog keeps ids, labels,
  availability and aliases; the strict schema overlay keeps the common envelope and the closed code
  sets.
gui_related: true
gui_classification_reason: Defines the arguments of user-visible Plan Compile pause, resume, cancel, retry, inspection, recompile and Open Build commands.
depends_on: [UCC-230, UCC-097, UCC-098, DL-333, DL-341, CV-333, PNC-010, PNC-011, PNC-014]
unblocks: []
acceptance_criteria:
  - Every command that UCC-230 routes to PNC-037 has exactly one definition in the block below.
  - Every field has a vocabulary type, required, default and provenance; every gap field says what was missing.
  - error_codes and disabled_reason_codes stay inside the overlay's closed sets.
  - No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.
validation_surfaces:
  - python3 scripts/pm-command-payload-defs-check.py
  - python3 scripts/pm-plan-index.py validate
risk_class: command_payload_shape_drift
reasoning_tier: high
context_scope: ucc_049_105_typed_definitions
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/UI_Command_Catalog.md]
node_compile_hint: {mode: command_payload_definitions, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "T3 thread 1338d738-7bb4-47b2-852e-38a876cb8521, 2026-11-05T02:48:03Z: Jared's answer \"approve all\" to Q5"
  - "Plans/prd_planning_runtime_contracts.json ui_command_contracts and plan_compile_runtime (field lists under the catalog ids; DL-333 resolution 1)"
  - "/mnt/Cursor/PuppetMaster-Evidence/closure-reaudit-20261104/owner-answers/q5/inventory.jsonl"
preserved_exact_tokens: [cmd.plan_compile.pause, cmd.plan_compile.resume, cmd.plan_compile.cancel, cmd.plan_compile.retry, cmd.plan_compile.inspect_blocker, cmd.plan_compile.inspect_evidence, cmd.plan_compile.inspect_assignment, cmd.plan_compile.request_bounded_recompile, cmd.plan_compile.open_build]
negative_constraints:
  - Do not add payload fields to UI_Command_Catalog command rows.
  - Do not define a payload for an alias, retired, non-alias or source-lineage token; the runtime contract file's former ids are compatibility aliases and never dispatch.
  - Do not enable runtime launch through these definitions; bootstrap/v1 PlanCompile stays design_only_disabled (PNC-015 boundary).
owner_hints: [Plans/UI_Command_Catalog.md, Plans/plans_to_code_handoff.schema.json]
```

```yaml
command_payload_definitions:
  format: pm.command_payload_definitions.v1
  owner_unit: PNC-037
  overlay: Plans/UI_Command_Catalog.md#UCC-230
  definitions:
    - command_id: cmd.plan_compile.pause
      ucc_units: [UCC-098, UCC-097]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        compile_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.plan_compile.pause; PlanCompileRun state record identity compile_id (PNC-010 state machine, Plan_To_Node_Compilation.md:644)"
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
        owner_result: local:PlanCompilePauseResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      owner_state_codes:
        - {owner_state: compile_terminal, code: blocked_state_required}
      aliases: []
    - command_id: cmd.plan_compile.resume
      ucc_units: [UCC-098, UCC-097]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        compile_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.plan_compile.resume; PlanCompileRun state record identity compile_id (Plan_To_Node_Compilation.md:644)"
        resume_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.plan_compile.resume; compile wave contracts and resume routes carry resume_ref (PNC-010, Plan_To_Node_Compilation.md:644; PNC-011 stage-card route objects with optional resume_ref, :717); guard resume_ref_valid"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:PlanCompileResumeResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      owner_state_codes:
        - {owner_state: missing_resume_ref, code: blocked_state_required}
      aliases: []
    - command_id: cmd.plan_compile.cancel
      ucc_units: [UCC-098, UCC-097]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        compile_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.plan_compile.cancel; PlanCompileRun state record identity compile_id (Plan_To_Node_Compilation.md:644)"
        cancel_reason:
          type: string
          required: true
          default: none
          provenance: gap
          gap_note: >-
            The runtime contract names cancel_reason with no type or bounds; JUDGMENT: typed string
            with no bounds.
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:PlanCompileCancelResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      owner_state_codes:
        - {owner_state: mutation_already_active, code: blocked_state_required}
      aliases: []
    - command_id: cmd.plan_compile.retry
      ucc_units: [UCC-098, UCC-097]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        compile_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.plan_compile.retry; PlanCompileRun state record identity compile_id (Plan_To_Node_Compilation.md:644)"
        stage_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.plan_compile.retry; stage_card required field stage_id, a canonical registry stage_name (PNC stage-card contract, Plan_To_Node_Compilation.md:717)"
        repair_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.plan_compile.retry; guard stage_retry_allowed over the recorded repair; the history column's currentness-token input has no runtime field"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:PlanCompileRetryResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      owner_state_codes:
        - {owner_state: stage_not_retryable, code: blocked_state_required}
      aliases:
        - {command_id: cmd.plan_compile.retry_stage, kind: compatibility_alias,
           source: "Plans/prd_planning_runtime_contracts.json ui_command_contracts alias_command_ids; UCC-230 non_definition_tokens (DL-333 resolution 1)"}
    - command_id: cmd.plan_compile.inspect_blocker
      ucc_units: [UCC-098, UCC-097]
      command_kind: navigation_wrapper
      response_kind: local_projection
      args:
        compile_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.plan_compile.inspect_blocker; PlanCompileRun state record identity compile_id (Plan_To_Node_Compilation.md:644)"
        blocker_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.plan_compile.inspect_blocker; PlanCompileRun state record carries blockers; guard blocker_exists"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_route, invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      owner_state_codes:
        - {owner_state: blocker_missing, code: blocked_state_required}
      judgments:
        - key: error_codes
          choice: [invalid_route, invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
          gap_note: >-
            The narrowing rule adds stale_projection for a domain_action or when the disabled reasons include it;
            this navigation_wrapper's only disabled reason is blocked_state_required (owner state blocker_missing). It
            is added because the runtime row's stale_projection_policy refresh_blocker_projection_before_open
            (Plans/prd_planning_runtime_contracts.json ui_command_contracts) refreshes the projection before
            the open, so a stale projection is refused at dispatch and travels in stale_projection.
        - key: response_kind
          choice: local_projection
          gap_note: >-
            The runtime row is a navigation_wrapper whose result_contract is only route_target and whose receipt
            effect is inspection_opened (Plans/prd_planning_runtime_contracts.json ui_command_contracts), and its
            wiring row asks only for a no-persist receipt or route/open disposition (catalog.plan_compile_inspect_blocker).
            Canon does not say whether that is an owner result. Choice: a local projection. The route is applied as
            the command's route/open disposition, and the inspection_opened receipt travels as the CV-333 response's
            own receipt_ref, which carries the "actual dispatch/route/owner receipt" (Contracts_V0.md:1929), so no
            owner result is defined. cmd.plan_compile.open_build is modelled differently because PNC canon gives it
            an explicit receipt and a route_open effect.
      aliases: []
    - command_id: cmd.plan_compile.inspect_evidence
      ucc_units: [UCC-098, UCC-097]
      command_kind: navigation_wrapper
      response_kind: local_projection
      args:
        compile_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.plan_compile.inspect_evidence; PlanCompileRun state record identity compile_id (Plan_To_Node_Compilation.md:644)"
        evidence_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.plan_compile.inspect_evidence; compile waves carry durable_evidence_refs (Plan_To_Node_Compilation.md:644); guard evidence_exists"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_route, invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      owner_state_codes:
        - {owner_state: evidence_missing, code: blocked_state_required}
      judgments:
        - key: error_codes
          choice: [invalid_route, invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
          gap_note: >-
            The narrowing rule adds stale_projection for a domain_action or when the disabled reasons include it;
            this navigation_wrapper's only disabled reason is blocked_state_required (owner state evidence_missing). It
            is added because the runtime row's stale_projection_policy refresh_evidence_projection_before_open
            (Plans/prd_planning_runtime_contracts.json ui_command_contracts) refreshes the projection before
            the open, so a stale projection is refused at dispatch and travels in stale_projection.
        - key: response_kind
          choice: local_projection
          gap_note: >-
            The runtime row is a navigation_wrapper whose result_contract is only route_target and whose receipt
            effect is evidence_opened (Plans/prd_planning_runtime_contracts.json ui_command_contracts); its wiring row
            asks only for a no-persist receipt or route/open disposition. Canon does not say whether that is an owner
            result. Choice: a local projection: the route is the command's route/open disposition and
            evidence_opened travels as the CV-333 response's receipt_ref (Contracts_V0.md:1929), as for
            cmd.plan_compile.inspect_blocker.
      aliases: []
    - command_id: cmd.plan_compile.inspect_assignment
      ucc_units: [UCC-098, UCC-097]
      command_kind: navigation_wrapper
      response_kind: local_projection
      args:
        compile_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.plan_compile.inspect_assignment; PlanCompileRun state record identity compile_id (Plan_To_Node_Compilation.md:644)"
        assignment_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.plan_compile.inspect_assignment; compile wave contracts carry assignment_id (Plan_To_Node_Compilation.md:644); guard assignment_exists"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: none
      error_codes: [invalid_route, invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      owner_state_codes:
        - {owner_state: assignment_missing, code: blocked_state_required}
      judgments:
        - key: error_codes
          choice: [invalid_route, invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
          gap_note: >-
            The narrowing rule adds stale_projection for a domain_action or when the disabled reasons include it;
            this navigation_wrapper's only disabled reason is blocked_state_required (owner state assignment_missing). It
            is added because the runtime row's stale_projection_policy refresh_assignment_projection_before_open
            (Plans/prd_planning_runtime_contracts.json ui_command_contracts) refreshes the projection before
            the open, so a stale projection is refused at dispatch and travels in stale_projection.
        - key: response_kind
          choice: local_projection
          gap_note: >-
            The runtime row is a navigation_wrapper whose result_contract is only route_target and whose receipt
            effect is assignment_opened (Plans/prd_planning_runtime_contracts.json ui_command_contracts); its wiring
            row asks only for a no-persist receipt or route/open disposition. Canon does not say whether that is an
            owner result. Choice: a local projection: the route is the command's route/open disposition and
            assignment_opened travels as the CV-333 response's receipt_ref (Contracts_V0.md:1929), as for
            cmd.plan_compile.inspect_blocker.
      aliases: []
    - command_id: cmd.plan_compile.request_bounded_recompile
      ucc_units: [UCC-098, UCC-097]
      command_kind: domain_action
      response_kind: owner_operation
      args:
        compile_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.plan_compile.request_bounded_recompile; PlanCompileRun state record identity compile_id (Plan_To_Node_Compilation.md:644)"
        invalidated_refs:
          type: list
          required: true
          default: none
          item: {type: ref}
          provenance: canon
          source: "runtime contract payload_contract cmd.plan_compile.request_bounded_recompile; the history column names affected PlanUnit refs; guard invalidated_refs_present"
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
        owner_result: local:PlanCompileBoundedRecompileResultV1
      error_codes: [invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      owner_state_codes:
        - {owner_state: no_invalidated_refs, code: blocked_state_required}
      aliases: []
    - command_id: cmd.plan_compile.open_build
      ucc_units: [UCC-098, UCC-097]
      command_kind: navigation_wrapper
      response_kind: owner_operation
      args:
        plan_compile_run_id:
          type: id
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.plan_compile.open_build; overlay UCC-096..UCC-100 optional identity plan_compile_run_id; DL-333 resolution 1 (PlanCompileRun identity the catalog names)"
        build_started_ref:
          type: ref
          required: true
          default: none
          provenance: canon
          source: "runtime contract payload_contract cmd.plan_compile.open_build; guard build_started_exists over the durable BuildStarted projection; the history column's target-artifact-or-route input rides the result route"
      owner_request: none
      result:
        response: Plans/ui_command_response.schema.json
        owner_result: local:PlanCompileOpenBuildResultV1
      error_codes: [invalid_route, invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
      disabled_reason_codes: [blocked_state_required]
      owner_state_codes:
        - {owner_state: activation_not_active, code: blocked_state_required}
      judgments:
        - key: error_codes
          choice: [invalid_route, invalid_args, permission_denied, stale_projection, blocked_state_required, handler_unavailable, internal_error]
          gap_note: >-
            The narrowing rule adds stale_projection for a domain_action or when the disabled reasons include it;
            this navigation_wrapper's only disabled reason is blocked_state_required (owner state activation_not_active). It
            is added because the runtime row's stale_projection_policy "open only after durable BuildStarted projection"
            (Plans/prd_planning_runtime_contracts.json ui_command_contracts) makes the open depend on a current
            projection, so a stale projection is refused at dispatch and travels in stale_projection.
        - key: response_kind
          choice: owner_operation
          gap_note: >-
            The runtime row is a navigation_wrapper with result_contract route_target and receipt effect build_opened,
            the same shape as the inspect rows. It is owner_operation, unlike them, because PNC canon calls it "a
            route/open or post-build reveal command with projected availability, disabled reason, and explicit
            receipt" (Plan_To_Node_Compilation.md:913) and its wiring rows give it a route_open effect that opens the
            build route or records a disabled route/open receipt (catalog.plan_compile_open_build,
            orchestrator.plan.compile.open_build). Canon does not state the response_kind itself.
      aliases: []
  results:
    PlanCompilePauseResultV1:
      fields:
        compile_pause_receipt: {type: ref, required: true, default: none, provenance: gap, gap_note: "result_contract token of the runtime row; no typed result contract"}
    PlanCompileResumeResultV1:
      fields:
        compile_resume_receipt: {type: ref, required: true, default: none, provenance: gap, gap_note: "result_contract token of the runtime row; no typed result contract"}
    PlanCompileCancelResultV1:
      fields:
        compile_cancel_receipt: {type: ref, required: true, default: none, provenance: gap, gap_note: "result_contract token of the runtime row; no typed result contract"}
    PlanCompileRetryResultV1:
      fields:
        stage_retry_receipt: {type: ref, required: true, default: none, provenance: gap, gap_note: "result_contract token of the runtime row; no typed result contract"}
    PlanCompileBoundedRecompileResultV1:
      fields:
        bounded_recompile_receipt: {type: ref, required: true, default: none, provenance: gap, gap_note: "result_contract token of the runtime row; no typed result contract"}
    PlanCompileOpenBuildResultV1:
      fields:
        route_target: {type: contract, ref: Primitive:RouteTarget, required: true, default: none, provenance: gap, gap_note: "result_contract token of the runtime row; the resulting build or build-artifact route the history column names"}
        receipt_ref: {type: ref, required: true, default: none, provenance: gap, gap_note: "build_opened effect of the runtime row; PNC-014 requires an explicit receipt; no typed result contract"}
```

## Rule fixtures at WorkNode request creation (DL-512, 2026-11-25)

### PNC-038 - Rule Fixtures Bound At WorkNode Request Creation

```yaml
plan_unit_id: PNC-038
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  When PlanCompile drafts WorkNodeRequest records (PNC-013), every rule of every contract reaches a node as tests in
  that node's test_binding. A node's contracts are the contracts its source_plan_unit_ids and
  source_acceptance_unit_ids reach through an owner_reference or consumer_reference edge (PNC-016). Each rule's test target is fixed during WorkGraph construction (PNC-016), before WorkNodeRequest construction, so
  that any ordering edge the target needs is part of the graph that is validated. A rule whose enforcement one node's
  source_acceptance_unit_ids own binds to that node. A rule whose enforcement is split across several nodes, or that no
  single node owns, binds to one fixture owner designated among the nodes whose source units hold the contract's
  owner_reference, and that node's completion must follow every other node that implements a part the rule's
  fixtures exercise (every other owner_reference node when no node's source units own the rule). The companion's
  deterministic designation rule picks it among the candidates for which those ordering edges keep the graph acyclic
  and in phase order, preferring a candidate the graph already orders after all of them, and WorkGraph construction
  adds to its required_before_completion every such node not already ordered before it; when no candidate qualifies,
  the rule has no lawful target. The same ordering holds whichever node a rule binds to: its completion must follow every other node in the
  compile that implements a surface the rule's fixtures exercise, a prior state reached through another node's
  operation included, WorkGraph construction adding each such node not already ordered before it to its
  required_before_completion, a single owner whose added edges would leave the graph cyclic or out of phase order
  having no lawful target, and an exercised surface enforced outside the write scope being reached in the exact owner
  build the node resolves, as the verification route below states. Those fixtures count toward the bound node's
  completion only when they ran against its final build together with the completed outputs of every other node they
  exercise, all named in their TestRunReceipt; a pass on an earlier or partial build never counts
  (Plans/Automated_Testing_System.md#ATS-401). Write-scope membership and the execution target are fixed per rule
  surface at WorkGraph construction, so one rule can have surfaces on both sides: a surface enforced inside the write
  scope follows the owner and split-output ordering above, and a surface enforced outside it follows the verification
  route below. A rule surface whose enforcement lies
  outside the compile's write scope, as when the compile reaches its contract only through consumer_reference edges, is
  verified rather than rebuilt: each node in the compile that reaches the contract binds that surface's required tests
  exactly as this unit produces them for a rule inside the write scope, for the plan version the compile consumes,
  and runs them directly against the enforcing owner's built surfaces, in the exact owner build or deployment the
  receiving node resolves for the work being certified, through a generated or independently checked adapter and never
  through the receiving node's own code (for a multi-step fixture, its certified step does so, while each
  earlier step keeps its own surface's rules); each surface ends in the same dispositions, and the owner's existing tests never
  stand in for a required case. A run counts, for either outcome, only when its TestRunReceipt binds the immutable
  identity of the owner build it ran against and that identity matches the owner dependency the receiving node's final
  build resolves; a refusal counts only when that owner build produced it, a run against any other owner build never
  counts, a changed owner dependency needs a fresh run, and a node with no automatic route to that exact build records
  a test gap whose test_gap_policy PlanCompile sets as this unit states below, except that a gap whose missing
  piece is the owner build itself is block_completion and names that build. A failing test keeps the receiving node incomplete until a valid run of it passes:
  an adapter or harness fault goes through the test-harness repair route (Plans/Executor_Protocol.md#EP-101 and
  #EP-102) and the test reruns, while a failure that reproduces directly against that same owner build is an
  enforcement defect of that owner and goes to it through a successor plan (PNC-015). Every multi-step fixture, whether its earlier steps set up prior state or issue a value its certified (last) step uses, runs each step on its own declared surface under its own build, scope and access rules, the direct-owner and
  no-proxy rules above applying to its certified step where that step's surface is enforced outside the write scope
  (a sequence may also include actions the test harness supports, such as a cut, a restart or a clock advance, which the generated adapter runs against the same build, which bind no surface and earn no credit, and whose failure goes to the test-harness route); it is unsatisfied whenever a step misses its expected outcome or effects, a value is missing or a substituted input fails the approved reference check, and a failure goes to the component the run's evidence identifies: the node or out-of-scope owner that implements the failing step (an owner through a successor plan), the adapter or harness through the test-harness route (a capture or substitution fault included), or the approved recipe or expectation through a successor plan; a certified-step failure counts as reproducing against the owner build only when every earlier step met its
  expected outcome and effects and the certified step's exact input passed the approved reference check. No change to the receiving node's own code can satisfy such a failure of the certified step; a change to which owner build it resolves only
  changes the build the test must run against and needs a fresh run, and that build must implement the plan version the
  compile consumes. A change to an approved fixture or its expectation likewise arrives only through a successor
  plan. A
  rule left without a lawful target, because the edges it needs would create a cycle or break the graph's phase order
  or no node in the compile can receive it, goes through the WorkGraph construction stage's repair route (PNC-016),
  and if repair gives it no target, compile certification fails closed with a finding naming the rule. A contract's rules are its schema rules (the contract's effective validation assertions as Plans/Planning_Wizard.md#PWIZ-111 defines them, with each member of
  a required list or other per-member constraint as its own rule and that member part of the refusal's identity), its
  declared failure results and its acceptance criteria, and each kind of rule gets its own tests. A schema rule gets one payload fixture for each polarity the approved contract makes possible for its effective
  assertion, so that together they fail a validator that drops the rule, wherever dropping it can change the approved outcome, or rejects every valid value of the active field, and, with the contrasting control below, one that applies an if-selected assertion on a route its selector does not select (the companion's validation scenarios fix that fault set): a refusing payload the whole contract refuses because of that rule alone, by the companion's
  attribution, expected to be refused, and a passing payload that reaches and satisfies that same assertion in the
  same applicable branch or route, keeping the intended field or branch active (an optional field present), expected
  to be accepted; the passing polarity counts as impossible only on recorded code evidence that no accepted input reaches and satisfies the assertion in its branch (as with a false subschema), and the refusing polarity only on recorded code evidence of a kind the companion defines and validates (such as catching rules that always refuse every violation first, which is a named gap, a selector that guarantees the assertion, or a deletion that changes no approved outcome); where the bounded search records code evidence that no attributable refusal demonstrates the assertion's deletion, a recorded deletion witness, a payload whose whole-contract outcome changes when just that assertion is deleted, bound with its original approved outcome (accepted, or refused by an enclosing wrapper), is the rule's required test for the refusing polarity and earns deletion-detection credit, never refusal credit; any other impossible polarity needs no fixture and earns no credit, a polarity missing without that evidence or witness is a test gap, and the companion fixes the evidence kinds and the proof method; for an assertion an if selects, the passing payloads include one on each
  route that can accept a payload under the whole approved contract (a route the contract requires to accept but for
  which no valid case exists keeps its finding or test gap) and, as an additional case, wherever the contract admits one, a contrasting accepted control: an input that breaks the assertion on a route that does not select it, with any routing fields that route requires, expected to be accepted; it reuses a selector-switched refusing payload where that payload is valid on the other route, and is otherwise generated separately. A declared failure result gets two behaviour fixtures: an input that
  meets its failing condition, expected to be refused with that failure's code, and its passing neighbour, expected to be accepted, defined once here and used wherever this unit names it. The failure's route is fixed by the selectors the approved contract uses to choose outcomes (such as a declared mode, version, discriminator or selector), and an evidenced limit cites, with their codes and spans, the approved refusal outcomes, schema refusals and the failure's own among them, whose conditions code checks
  together cover every input on a route or surface. Where the failure's route admits an accepted call, the neighbour is an approved accepted call on that route: it keeps those selectors, removes the failing condition and keeps the rest of the refusing input wherever that is
  accepted, and otherwise changes only the further inputs, coupled fields or prior state that acceptance on that route
  requires, recording each with the approved rule or invariant that requires it; where code establishes that every accepted
  call on that route still meets the failing condition because an approved earlier success shadows the failure there (a
  replay or no-op), the neighbour is that bound success with its effect assertions instead. Where an evidenced limit shows that the route admits none and the surface accepts a call on another route, the neighbour is that approved accepted alternate, keeping every other input the alternate admits and changing only what its approved input requires, with the route's limit recorded; this holds however the route is closed: by a failing condition that names its selector alone, as a retired version's may, by one that adds predicates every valid input on the route meets, or by other approved refusals covering the inputs it leaves. Only where an evidenced limit shows that a surface the contract does not declare refusal-only admits no accepted call on any route does the refusal bind alone there, with that limit recorded, and where the approved contract establishes none of these, that surface is silent on acceptance as stated below. The companion fixes how the selectors are identified, how an evidenced limit's coverage is checked and how the
  neighbour's further changes and, where several routes accept, its alternate are chosen deterministically, and any separately required successful route binds under its own approved expectation; on a surface the contract declares refusal-only, the refusing fixture binds with its stated effect
  assertions and the record states why an accepted call is outside the contract, while a lawful control on a distinct
  surface keeps its own binding. When code establishes that earlier approved outcomes on a surface, one alone or several together, cover every
  input meeting a declared failure's condition before that failure can be reached (as when a schema bound always
  refuses first, two ordered checks split the failing inputs between them, or a binding answers a repeat with a stated
  no-op success), the declared failure is a shadowed refusal on that surface: its reachable outcomes bind as the
  contract actually produces them, one input for each earlier outcome that first catches some input meeting the
  condition, each expected with that outcome's code or stated success and its stated effects, its passing neighbour as
  defined above still binds (where that definition leaves the refusal alone, the shadowed outcomes bind alone with
  their effect assertions and the evidenced limit), and the shadowed result is recorded with that coverage evidence
  and the reason the inner refusal cannot be reached there, and earns no independent coverage credit. Shadowing is judged per declared surface: a
  separately declared owner surface that can reach the original result binds that result's own required tests under
  the ordinary disposition and gap policy. A search that ends without that coverage evidence leaves a test gap. Where the owner contract forbids automated
  access to an action (a human-only action), the missing automatic route is an owner prohibition, not a missing
  harness: any rule whose required test would have to invoke that action to observe its expected result, whether an accepted
  call, a declared failure's passing neighbour or a refusal inside the action, takes the human-only disposition there: the automated boundary and lifecycle checks the owner permits
  (such as the outer refusal of automated access and redacted lifecycle observations) are that surface's required
  tests, each bound and recorded with exactly what it proves, and the human interaction, with any result only it can
  reach, stays outside automated coverage. A plan that
  requires stronger proof than the owner permits is a PWIZ-110 contradiction finding carrying its existing PWIZ-012
  class; when planning missed it, PlanCompile records a finding naming the affected rule, its surface and the approved span that requires the
  prohibited proof, and fails certification closed,
  as for a rule with no lawful target, never assigning a class itself. A behavioural acceptance criterion (one with an input and an observable outcome)
  gets one behaviour fixture for each input condition it lists, each carrying the criterion's state and effect
  assertions and asserting the outcome the criterion states on its input or sequence: a refusal where the
  criterion prescribes one, otherwise the stated result, compared so that a wrong result fails (a duplicate delivery
  that must return the existing identity fails when another identity comes back). Any other acceptance criterion
  (a latency gate, a visual or browser check, an artifact that must not exist) binds its ATS-003 oracle as its test. A
  criterion that mixes both routes each stated obligation to a test that can verify it: its input-and-outcome
  obligations to behaviour fixtures and its measured ones, such as latency percentiles, to its ATS-003 oracle, one
  existing oracle covering several obligations when its evidence verifies all of them, and measured release assertions
  staying with the build.
  No contract is exempt from schema fixtures because its acceptance criteria use other oracles. The compile model writes
  behaviour fixtures, and where the referee is the tables of Plans/Planning_Wizard.md#PWIZ-111 a program makes them from
  the rows; each cites the exact span it comes from and keeps an immutable reference to that span in the
  approved plan version, and before it binds, code validates the fixture record, confirms that its input has the schema result the approved
  contract specifies for the case (valid where the case expects the operation to reach the owner's own checks, and
  refused with that refusal's identity where the case expects an earlier schema refusal, as a shadowed refusal does),
  checking only the literal parts and the declared output bindings of a step that uses a value an earlier step issues
  at run time, and checks its expected code against the declared failure codes and each earlier step's expected outcome against
  the approved contract; after substitution, the exact input of
  such a step must pass the approved reference check (the approved contract's schema validation with the companion's attribution, run from the approved plan version, never the build under test and never the referee) for the case's polarity and attribution before the fixture earns credit,
  and a missing output or a failed check leaves the fixture unsatisfied. Risky
  contracts add the cases of the planning referee check (Plans/Planning_Wizard.md#PWIZ-111). A fixture's expected
  outcome comes only from the approved contract and holds only what its bound surface's approved contract exposes:
  accepted with any stated result, or refused with the declared failure code and, when several schema rules share that
  code, the validator's error path (with the member for a per-member rule) that names the rule wherever that surface
  exposes it, a schema refusal reached early in a behaviour fixture included; every schema fixture records its
  isolated assertion, member and reference-validator path as provenance, never as an expectation its surface cannot
  report, and where a surface's exposed diagnostics cannot tell apart rules that share a code, its fixture certifies
  the shared refusal there with that coverage limit recorded, the rule's isolation being credited only on a bound
  surface that exposes the path, such as its built validator; a deletion witness keeps its target assertion's id for deletion-detection
  credit while its expected diagnostic is the one the approved contract actually reports, an enclosing wrapper's path
  included; an owner's semantic refusal is identified by its declared code together with
  the isolated case's state and effect assertions and any diagnostic its approved interface exposes, never by a
  validator path; every expected state comes from the owner-stated state and
  effect assertions. A referee case binds only when the
  approved contract states its expected outcome; a case where the referee and the contract disagree, or where the
  contract states no outcome, stays a design finding or gap evidence and never becomes a fixture, and the outcome the
  referee observed is recorded beside the case but never used as an expectation. A payload fixture record holds a
  fixture id, the contract ref, the rule id, the surface it certifies, the payload and its expected outcome; a behaviour fixture record holds the same fields with an input (a prior owner state plus an operation or event,
  or a short sequence) in place of the payload, its span reference, each earlier step's expected outcome and effects from the approved
  contract, and the owner-stated state and effect assertions that apply to either polarity; a payload fixture bound to an owner operation or event surface carries, the same
  way, the owner-stated state and effect assertions that apply to its payload's outcome there (such as a validation
  refusal that must leave owner state unchanged), and where a valid payload needs a value only the build issues at run
  time (such as a cursor the same session issues, or the run a Start issues before a Pause), the fixture binds through the companion's run-time value route
  instead of a literal, with the same schema cases and dispositions a literal payload would have: an immutable recipe,
  written, cited and checked before and after substitution like a behaviour fixture, whose earlier steps issue the
  value its last step, the certified step, uses, run as every multi-step fixture is run; and a recipe with no lawful
  route is a recorded test gap. A validator-bound fixture
  run through a declared consuming operation is judged on the validator's verdict alone, that operation's effects
  staying with its own fixtures. Each state and effect assertion a fixture carries is read through a declared
  observation surface
  (Plans/Planning_Wizard.md#PWIZ-110);
  a missing observation surface that already has a carried PWIZ-110 completeness finding keeps that disposition and is
  carried once, as a completeness gap, while one first found at compile time is an assertion test gap. Fixtures are listed in generated_test_ids (Plans/Automated_Testing_System.md#ATS-003); a bound oracle is listed in
  generated_test_ids, or in reused_test_ids when it is an existing test. A rule's surfaces are fixed by its kind: a declared failure result's are the callable surfaces in the interface
  bindings of the operations or events that declare it; a schema rule has one, its data shape's built validator (a
  declared consuming operation may be its run route, as Plans/Automated_Testing_System.md#ATS-401 allows), plus any
  owner surface on which the contract declares that shape's validation separately; a behavioural criterion's is the
  surface its input names; and an ATS-003 oracle criterion has one. No rule needs an accepted case on a surface the
  contract declares refusal-only. Only a declared failure result's callable surface that the contract does not declare refusal-only can be silent
  on acceptance: when
  its approved contract establishes on that surface none of the passing neighbour's cases defined above (an accepted call on the failure's route, an accepted alternate with the route's evidenced limit, or the surface's evidenced limit), that is the PWIZ-110
  completeness finding for an operation without its failure results, carried as a recorded gap that stands in for the
  missing neighbour while the refusing fixture still binds; a silent surface first found at compile time is a
  block_completion test gap for the missing neighbour naming that surface, and PlanCompile never assigns a PWIZ-012
  class itself. A schema rule, a behavioural criterion or an ATS-003 oracle criterion whose required tests are bound
  satisfies its disposition through them and needs no operation-level accepted call beyond them, and no completeness
  gap. Each rule ends in exactly one
  disposition on each of its surfaces, every surface's outcome and gaps counting toward the receiving node's completion
  for that rule, with coverage credit local to that surface: its required tests bound; on a surface whose owner forbids automated access, the human-only disposition, its
  permitted boundary and lifecycle checks bound as that surface's required tests; for a shadowed refusal, its reachable outcomes
  bound, with its passing neighbour as defined above, and the recorded coverage evidence;
  for a schema rule whose refusing payload cannot be isolated, its passing payload where one is required bound
  together with a named gap
  evidenced to the standard of Plans/Planning_Wizard.md#PWIZ-111 (code-established coverage of the rule by its catching rules, found by the bounded isolation search PWIZ-111
  defines, with the same generators and stopping condition at compile time), whether
  the planning check or PlanCompile's own code produced that evidence, as the disposition of the refusal, binding a recorded multi-rule input
  as a regression fixture only where the approved contract determines the refusal for that exact input, and never with
  single-rule coverage credit; or a test gap for each required test that is missing because it could not be
  produced, failed its pre-bind check, or has no automatic route. A PWIZ-111 budget test gap whose rule PlanCompile then
  covers with bound required tests stays as planning evidence only. A bound fixture with a missing assertion keeps the rule's disposition as bound, and that assertion's test gap
  still applies at completion. A writer-order family that PWIZ-111 listed by one bounded gap record keeps that record as planning evidence;
  PlanCompile carries at most one recorded-gap record for the part of the family still unbound after the cases it
  binds, naming that remainder and the tested representatives, with its own test_gap_policy, clears it when nothing
  remains, and that record keeps the node incomplete for the remaining coverage exactly as any other test gap under
  its policy does. A test gap is a recorded-gap record holding the rule id, the missing test or the
  missing assertion of a bound fixture, the reason, evidence refs, catching rules and its
  test_gap_policy, which PlanCompile sets under ATS-004 from what is actually missing, never from the planning
  check's search result alone: block_completion when the test or assertion itself is missing and an automatic route
  could run it (as when an isolation search ended on collisions against a runnable validator), and
  defer_non_executable_harness_candidate, recorded with its test-harness WorkNode request candidate, only when that
  automatic route is what is missing and the owner permits one; allow_with_disposition and not_applicable are never used for a rule's required
  test. A deferred harness candidate keeps the rule's required verification open: the node is not marked complete on
  it until the harness work lets the test run and pass (Plans/Executor_Protocol.md#EP-101). A completeness or design finding carried as a recorded gap (Plans/Planning_Wizard.md#PWIZ-110 and #PWIZ-111) keeps
  its PWIZ-012 gap class and is resolved under that class, outside the test-gap policies above; when the build resolves
  the missing detail, the resulting rule's tests bind through the successor plan (PNC-015). When a contract, or a resolved dependency its checks or tests use, changes after approval, the successor plan
  reruns its PWIZ-110 and PWIZ-111 checks
  and regenerates its tests, and the PlanDiffImpactReport (Plans/Executor_Protocol.md#EP-102) classifies each consuming
  node, with changed tests counting as an impact. The test_binding, test_case and test_run_receipt definitions in Plans/plans_to_code_handoff.schema.json do not yet
  carry payload fixture, behaviour fixture or recorded-gap records, or per-test outcomes with references to each
  recorded gap and its policy; that schema change is a required companion change before any compile uses this unit,
  it also fixes the per-keyword candidate generators and named-gap coverage conditions PWIZ-111 relies on, the fixture-owner designation rule and the TestRunReceipt fields that name a cross-node fixture's build inputs (a
  split rule's included) and an out-of-scope run's owner build, the run-time value route's recipe form, substitution and receipt evidence, the per-step evidence that attributes a multi-step fixture's failure, the applicable-route selector identification, the evidenced-limit coverage check, the deterministic choice of a passing neighbour (its changes beyond the failing condition and its alternate where several routes accept), the impossibility evidence kinds and their proof method, and its
  validation scenarios include a pattern rule and a length bound whose isolating witness must bind, a required list whose members each need their own refusal, a discriminated oneOf whose per-branch required member
  must bind an isolated refusal paired with a passing control in the same branch, so that a validator rejecting the
  otherwise valid matching branch fails that control, an active assertion whose declared alternate arm lies outside
  the enclosing shape's scope, that arm's own rules ending as named gaps on the enclosing const's code-established
  coverage with no passing payload, an assertion its selector guarantees on every input of its branch, with an
  accepted route control and no refusal, a false subschema whose only possible polarity is refusal, a oneOf arm whose constant's deletion only an accepted
  input from another arm can detect, a deletion-inert oneOf-arm rule that keeps its same-branch passing fixture with no refusing fixture, witness or
  gap, a oneOf arm where one payload's second match leaves the whole outcome unchanged, in which the same-branch passing control binds, the unchanged payload earns no witness credit, and, where the bounded search records code evidence that no attributable refusal demonstrates the deletion, a payload whose whole-contract outcome changes with the assertion deleted binds as the witness with its approved outcome, with no refusing fixture or test gap, a rule where a deletion
  witness and an attributable refusal coexist and the refusal must bind, a deletion detectable only through a wrapper refusal, bound as a witness with its approved
  outcome, a contrasting control that needs a different tested value from the isolated refusal and is generated
  separately, a human-only action bound by the automated boundary and lifecycle checks its owner
  permits, a human-only action whose only required outcome is a refusal inside it, a named shape that admits no valid input at all whose
  refusal is found from a directly constructed negative candidate, a branch switch the contract
  accepts and a branch switch refused only by an independent assertion (neither credited to the branch's rule), a negation, an optional field whose passing control must carry a valid value so that a validator rejecting every
  present value fails it, two independent semantic guards that share one declared code on a schema-valid input, a
  conditional selector whose contrasting accepted control must be accepted (an assertion applied on
  every route fails it), a refusal that must preserve state, and a replay that must return the right value without repeating its effect, and one case for each graph shape: a rule
  one node owns, a rule split across two parallel owner candidates with a fixture pass on an early or stale build that must not
  count, a rule enforced outside the compile's write scope whose existing owner tests, including one refusal that breaks
  two members at once, must not stand in for its required cases, and whose refusal a check added in the receiving
  node's code must not satisfy, and a run against a different owner build that produces the expected refusal but
  must not count, a split rule for which an implementing node and a later integration node both
  qualify, a candidate whose added edges would create a cycle, a rule
  with no lawful target, a declared failure that an earlier schema refusal shadows, whose case must bind, reach the built owner's validation and earn no independent
  coverage credit, and an absent owner build tested beside an existing owner build that lacks an automatic test route, a refusal-only
  surface certified by an executed denial with zero-effect evidence that still blocks when the refusal is missing or
  fails, a shadowed pair bound on one surface beside an ordinary test gap on a second surface, a shadowed failure on a
  refusal-only surface, a rule bound to both the standalone validator and a separately declared operation, where the operation still
  gives the approved result while the standalone validator is broken and the node must fail completion, a local
  operation beside a read-only standalone validator, where a passing receipt from a stale validator build leaves the
  node incomplete, a surface that admits no accepted call on any route, whose declared failure binds its refusal with
  the surface's evidenced limit, a shadowed failure on a closed route of a surface that accepts another route, where the neighbour is
  that accepted alternate and a build refusing every route with the earlier check's code must fail, a failure whose
  condition repeats its route's selector,
  where a cross-mode control would pass a faulty build and the neighbour keeps the selector, a retired version whose
  condition is its selector alone and one whose condition adds a payload predicate every schema-valid call on that
  version meets, where in both the neighbour switches to an accepted version and a build refusing every version with
  that code must fail, a closed legacy route whose inputs several refusal codes cover together, where the neighbour
  likewise switches to an accepted route, a failure whose only lawful refusing input also meets a later failure's
  condition, in its payload (a schema admitting only (0,0), (1,0) and (1,1), refused ZERO_X when x is 0 and then
  ZERO_Y when y is 0) or in its prior state (a missing record that cannot be ready), where the accepted same-route
  call changing both binds as the neighbour with those changes recorded, a payload refusal on an owner operation whose
  diagnostic matches while a forbidden append breaks the owner's unchanged-state assertion, which must fail
  completion, a failure shadowed on an outer surface by two ordered checks together (NEGATIVE for -1 and ZERO for 0
  before an inner NON_POSITIVE), whose reachable refusals bind with their own codes while the inner surface's own
  fixture still runs, a reader whose closed failure reply cannot carry the path of two schema rules sharing its code,
  where both isolated inputs bind with the complete reply and the coverage limit while the paths stay provenance,
  an append surface the contract declares refusal-only (a current writer whose every append, equal retries included,
  is prohibited), whose refusal and effect checks bind with no passing-neighbour gap while the historical reader keeps
  its own control, a reader whose valid cursor exists only as an output of the same session, bound through the
  run-time value route, where a malformed issued cursor that draws the expected shared refusal code for the wrong
  reason earns no credit, a close operation whose idempotent binding answers an
  already-closed record with a no-op success that binds with its no-write effect while the strict binding keeps its
  ALREADY_CLOSED fixture, a replay binding with no accepted fresh call, whose replay success is the neighbour beside a
  binding that can return the inner refusal, a Pause payload bound through the run-time value route after a fresh
  Start that issues its run identity and current revision, with Start and Pause in different nodes so that a Pause run
  before Start's completed output is in does not count and the receipt names that output, and a Start in scope before
  a pinned out-of-scope Pause owner, where a defective Start leaves the node incomplete and goes to Start's node, not to
  the Pause owner, a behaviour fixture whose local Resume puts a seeded run in Running before a pinned external Pause,
  where a defective Resume goes to Resume's node and a Pause proxied through that node earns no credit, a conforming
  cursor that the adapter corrupts during substitution, which goes to the test-harness route, a local certified step
  whose external prerequisite's receipt names an earlier owner dependency, which does not count, a write, a cut and a
  reopen whose cut is a harness action that earns no credit, a setup step that accepts but leaves the wrong state,
  which leaves the fixture unsatisfied even when the certified step returns the expected shared code, and a data
  shape consumed by two operations, one of them refusal-only, that gets one schema
  disposition and no blocking gap, a latency oracle that binds and runs with no operation-level accepted call and
  no completeness gap, and a surface silent on acceptance both carried from planning and first found at compile
  time.
  This unit specifies the binding
  only; it emits no NodeSeeds, WorkNodes, executable queues or build tasks.
gui_related: false
gui_classification_reason: Defines how compile artifacts carry test fixtures; no visual presentation.
depends_on: [DL-512, PNC-013, PNC-015, PNC-016, EP-101, EP-102, PWIZ-110, PWIZ-111, ATS-003, ATS-004]
unblocks: [ATS-401]
acceptance_criteria:
  - "Every rule of every contract gets a test target fixed at WorkGraph construction: the one node that owns its enforcement; a designated fixture owner, picked by the companion's deterministic rule among candidates whose added edges keep the graph lawful, whose completion follows every other node its fixtures exercise; or, for a rule surface enforced outside the compile's write scope, each node in the compile that reaches its contract, with the required tests and dispositions an in-scope rule gets, run against the enforcing owner's built surfaces, and no existing owner test standing in for a required case; whichever node a rule binds to, its completion follows every other node in the compile that implements a surface its fixtures exercise (a prior state reached through another node's operation included), and its fixtures count only when run on its final build with those nodes' completed outputs, all named in their receipt; a rule with no lawful target goes through the stage's repair route and otherwise fails certification closed."
  - "A test for a rule surface enforced outside the write scope runs directly against the exact owner build the receiving node resolves, never through the receiving node's code; a run counts only when its receipt binds that build's identity and it matches the receiving node's final owner dependency, a refusal only when that build produced it, and a changed owner dependency needs a fresh run; a failing test keeps the receiving node incomplete until a valid run passes, an adapter or harness fault is repaired through the test-harness route and the test reruns, and a failure that reproduces against the owner's surface waits for the owner's successor plan; in a multi-step fixture these rules apply to its certified step, each earlier step keeping its own surface's rules, and the owner's successor plan is awaited only after every earlier step met its expected outcome and effects and the certified step's exact input passed the approved reference check."
  - "Every rule ends in exactly one disposition on each of its surfaces as its kind fixes them (a declared failure's callable surfaces, a schema rule's built validator plus any separately declared validation surface, a behavioural criterion's named input surface, an oracle criterion's single one): its required tests bound; on a surface whose owner forbids automated access, the human-only disposition with its permitted boundary and lifecycle checks bound as that surface's required tests; for a declared failure that earlier approved outcomes, alone or together, always intercept on a surface (a stated no-op success included), its reachable outcomes bound, with its passing neighbour as defined above, and with code-established coverage evidence and no independent coverage credit for the shadowed result, while any other declared surface that reaches the original result binds that result's own required tests; a named gap evidenced to PWIZ-111's standard, by the planning check or by PlanCompile, for an unisolatable schema refusal, with its passing payload where one is required; or a test gap for each required test that could not be produced, failed its pre-bind check, or has no automatic route. Every surface's outcome and gaps count toward the receiving node's completion for that rule, with credit local to that surface; no rule needs an accepted case on a refusal-only surface; only a declared failure's callable surface can be silent on acceptance, as a carried completeness gap or, when first found at compile time, a block_completion test gap naming the surface; and a bound schema, behavioural or oracle test needs no operation-level accepted call beyond its own required tests."
  - "A schema rule's required tests are one payload for each polarity the approved contract makes possible (a refusal caused by that rule alone, and a passing payload that reaches and satisfies the same assertion in the same applicable branch), a passing payload excused only on recorded code evidence that no accepted input reaches and satisfies the assertion, and a refusing payload only on (recorded code evidence of a kind the companion defines (such as a named gap, a selector that guarantees the assertion, or a deletion that changes no approved outcome), or, where the bounded search records code evidence that no attributable refusal demonstrates the deletion, a recorded deletion witness whose whole-contract outcome changes when just that assertion is deleted, bound with its original approved outcome, which is then its required test), and for an assertion an if selects also a passing payload on each route that can accept a payload under the whole approved contract and, wherever the contract admits one, a contrasting accepted control that still breaks the assertion on a route that does not select it; a declared failure result's are a refusing input and its passing neighbour as defined above, or, only where that definition binds the refusal alone, the refusing input with the surface's evidenced limit recorded, or, on a surface the contract declares refusal-only, the refusing input with its stated effect assertions; or, on a surface the contract leaves silent, the refusing input with the carried completeness gap, or a block_completion test gap when first found at compile time, in place of the neighbour; a behavioural criterion's is one fixture per input condition it lists, each asserting its stated outcome so that a wrong result fails; any other criterion's is its ATS-003 oracle, and a mixed criterion routes each stated obligation to a test that can verify it; no contract is exempt from schema fixtures; each member of a required list or other per-member constraint that stays per-member after the companion's attribution is its own rule, with its own refusing fixture wherever that polarity is possible; on a surface whose owner forbids automated access, any required test that would have to invoke the prohibited action is the owner's permitted boundary and lifecycle checks, and a plan demanding stronger proof is a PWIZ-110 contradiction finding at planning or, when planning missed it, a closed compile failure naming the rule, surface and span."
  - "Every behaviour fixture, and every payload fixture bound to an owner operation or event surface, carries the owner-stated state and effect assertions that apply to its polarity or outcome there, each read through a declared observation surface; where a surface is missing, the carried PWIZ-110 completeness gap stands, or an assertion test gap if the gap was first found at compile time."
  - "Every expected outcome comes from the approved contract and expects only diagnostics the bound surface's approved contract exposes, a schema fixture's isolated assertion, member and reference-validator path otherwise kept as provenance with the coverage limit recorded; a referee case that disagrees with the contract or lacks a contract outcome never binds, and observed planning outcomes are kept only as evidence."
  - "Every behaviour fixture cites its source span and keeps an immutable reference to that span in the approved plan version; before it binds, code validates the fixture record, confirms that its input has the schema result the approved contract specifies for the case, an expected earlier schema refusal included (for a step that uses a value an earlier step issues at run time, its literal parts and declared output bindings), and checks its expected code against the declared failure codes and each earlier step's expected outcome against the approved contract; after substitution, that step's exact input must pass the approved reference check (the approved contract's schema validation with the companion's attribution, run from the approved plan version, never the build under test and never the referee) before the fixture earns credit."
  - "A payload that needs a value the build issues at run time binds through the run-time value route as an immutable, cited recipe with the same schema cases and dispositions as a literal payload, run as every multi-step fixture is run; a recipe with no lawful route is a recorded test gap."
  - "Every multi-step fixture runs each step on its own declared surface under its own build, scope and access rules, the direct-owner and no-proxy rules applying to its certified step where that step's surface is enforced outside the write scope, and harness actions such as a cut binding no surface and earning no credit; it is unsatisfied when a step misses its expected outcome or effects, a value is missing or a substituted input fails the approved reference check; a failure goes to the component the run's evidence identifies (the implementer of the failing step, the adapter or harness through the test-harness route, or the approved recipe or expectation through a successor plan), and a certified-step failure counts against its owner build only after every earlier step met its expected outcome and effects and the certified step's exact input passed the approved reference check."
  - "Every generated payload and behaviour fixture names the surface it binds to, and the fixtures for two separately declared surfaces of one rule stay distinguishable in the emitted bindings."
  - "A named-gap regression input binds only where the approved contract determines its refusal, and never with single-rule coverage credit."
  - "A bounded writer-order record from planning is narrowed at compile time to at most one gap for the still-unbound remainder and cleared when none remains; a test gap's test_gap_policy is set by PlanCompile from what is actually missing: block_completion when an automatic route exists for the missing test or assertion, defer_non_executable_harness_candidate only when the route itself is missing, a missing owner build always block_completion naming that build and never a harness candidate, and a deferred candidate keeps the rule's verification open under EP-101; allow_with_disposition and not_applicable are never used for a rule's required test."
  - "A change after approval to a contract or to a resolved dependency its checks or tests use reruns its checks in the successor plan and regenerates its tests, and the PlanDiffImpactReport classifies every consuming node."
  - "The handoff schema change for payload fixture, behaviour fixture and recorded-gap records, and for per-test outcomes in test_run_receipt, is a recorded companion change, required before any compile uses this unit; it also fixes the per-keyword candidate generators, the named-gap coverage conditions, the effective-assertion definitions and refusal attribution for applicators, the per-member identity, the fixture-owner designation rule, the TestRunReceipt fields that name a cross-node fixture's build inputs (a split rule's included) and an out-of-scope run's owner build, the run-time value route's recipe form, substitution and receipt evidence, the per-step evidence that attributes a multi-step fixture's failure, the applicable-route selector identification, the evidenced-limit coverage check, the deterministic choice of a passing neighbour (its changes beyond the failing condition and its alternate where several routes accept), the impossibility evidence kinds and their proof method, with the
  pattern, length-bound, required-member, discriminated-oneOf same-branch control, out-of-scope alternate arm, selector-guaranteed assertion, false subschema, a named shape with no valid input whose refusal binds from a directly constructed negative candidate, a oneOf arm deletion caught by another arm's accepted input, a deletion-inert oneOf-arm rule keeping its passing fixture with no refusing fixture, deletion witness or test gap, a second match leaving one payload's whole outcome unchanged, in which the same-branch passing control binds, the unchanged payload earns no witness credit, and, where the bounded search records code evidence that no attributable refusal demonstrates the deletion, a payload whose whole-contract outcome changes with the assertion deleted binds as the witness with its approved outcome, with no refusing fixture or test gap, a witness beside an attributable refusal where the refusal binds, a wrapper-refusal witness bound with its approved outcome, a separately generated contrasting control, a human-only action bound by its permitted checks, a human-only action whose only required outcome is a refusal inside it, branch-switch, independent-assertion, negation,
  conditional-selector contrasting-control, optional-field passing-control, shared-code semantic-guard, state-preserving refusal and replay scenarios, and one scenario for each graph shape (a single owner, split parallel owners with an early or stale-build pass that must not count, enforcement outside the write scope whose existing owner tests must not stand in for its required cases and whose refusal the receiving node's own check or a different owner build must not satisfy, an integration node that also qualifies as fixture owner, a candidate whose edges would create a cycle, no lawful target, a shadowed declared failure, an absent owner build, a refusal-only surface, a rule bound to both the standalone validator and a separately declared operation where the separately declared operation keeps giving the approved result while the broken standalone validator fails its bound test and completion, a shadowed pair beside a gap on a second surface, a shadowed failure on a refusal-only surface, a shape consumed by a refusal-only operation, a latency oracle with no accepted call and no gap, a silent surface carried and first found at compile time, a local operation beside a read-only standalone validator whose stale-build receipt leaves the node incomplete, a surface with no accepted call on any route bound with its evidenced limit, a shadowed failure on a closed route whose neighbour is the surface's accepted alternate, a failure condition that repeats its route selector, a retired version whose condition is its selector alone or adds a predicate every valid call on that version meets, a closed route covered by several refusal codes whose neighbour is an accepted alternate route, a refusing input or prior state that meets two failures' conditions whose neighbour changes both on the same route, a payload refusal on an owner operation whose forbidden append fails completion, a failure shadowed by two earlier checks together, a closed reply that cannot carry the path of two rules sharing its code, a refusal-only append surface that binds with no passing-neighbour gap, a payload needing a session-issued cursor, where a malformed issued cursor earns no credit, an idempotent no-op that shadows an inner refusal on one binding, a replay success that is its route's only accepted call, a Pause payload after a Start in another node, where a run before Start's output is in does not count and the receipt names it, a Start in scope before a pinned out-of-scope Pause, where a defective Start is a defect of Start's node, a local Resume before a pinned Pause with a literal input, a cursor the adapter corrupts, which goes to the harness route, a stale external prerequisite receipt that does not count, a write-cut-reopen sequence, and a setup step that leaves the wrong state)."
  - "A carried completeness or design gap keeps its PWIZ-012 class and is resolved under that class, not under the test-gap policies."
  - "No NodeSeeds, WorkNodes, executable queues, final node manifests, production build tasks, implementation files or source code are created by this PlanUnit."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
  - python3 scripts/pm-plans-verify.py validate-prd-planning-runtime-contracts
risk_class: weak_test_oracle
reasoning_tier: high
context_scope: worknode_test_binding
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/Automated_Testing_System.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: worknode_test_binding_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-512
  - "pm-mail 1125004841-a1d8 (pm-ea-lead, 2026-11-25): a credited kill is a negative fixture and its control a positive one; per-rule fixtures for the other families must come from the WorkNode compiler, the builder or the tooling"
preserved_exact_tokens:
  - "payload fixture"
  - "behaviour fixture"
  - "recorded-gap record"
  - "generated_test_ids"
  - "test_gap_policy"
  - "required_before_completion"
  - "PlanDiffImpactReport"
negative_constraints:
  - Do not count a named gap, a test gap or a rule without its required tests as passing; on a surface whose owner forbids automated access, the permitted boundary and lifecycle checks are its required tests.
  - Do not use an outcome the referee observed as a fixture's expected outcome; only the approved contract sets expectations.
  - Do not exempt a contract's schema rules from their required schema cases, bound as payload fixtures or through
    the run-time value route, and do not invent an opposite-polarity test for a behavioural criterion that prescribes none.
  - Do not give a rule's required test the test_gap_policy allow_with_disposition or not_applicable.
  - Do not create WorkNodes, NodeSeeds or build tasks from this unit.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Automated_Testing_System.md, Plans/Planning_Wizard.md, Plans/Executor_Protocol.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-512, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-013, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-015, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-016, ContractName:Plans/Executor_Protocol.md#EP-101, ContractName:Plans/Executor_Protocol.md#EP-102, ContractName:Plans/Planning_Wizard.md#PWIZ-110, ContractName:Plans/Planning_Wizard.md#PWIZ-111, ContractName:Plans/Automated_Testing_System.md#ATS-003, ContractName:Plans/Automated_Testing_System.md#ATS-004

### PNC-039 - WorkNode Requests From Deferred Acceptance Criteria Stay Blocked

Jared chose on 2026-11-29 (card TS-K4, answer C) that a requirement whose criteria he approved deferring is not built
until real criteria are written from its text and pass the planning spec checks (Plans/Planning_Wizard.md#PWIZ-112).

```yaml
plan_unit_id: PNC-039
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  When PlanCompile drafts a WorkNodeRequest (PNC-013) whose source_plan_unit_ids include a requirement (a PlanUnit
  of any unit_type, as PWIZ-112 uses the word) with a current user_approved_incomplete_item in state approved or criteria_added that defers its acceptance criteria to WorkNode creation
  (Plans/Planning_Wizard.md#PWIZ-112), that drafting meets the item's reopen condition, WorkNodeRequest creation. The
  request is drafted with status blocked and names the item among its blocker refs, and it stays blocked, so Executor
  intake cannot accept it and no WorkNodeRecord is materialized from it, until all four of these hold. First,
  acceptance criteria are written from the requirement's canonical_text during PlanCompile, before any implementation
  attempt of the request: each gives an input and the observable outcome the text states for it, or, for an
  obligation the text states without an input (a latency gate, a visual check), the ATS-003 oracle that verifies it,
  none adds behaviour the text does not state, and a detail the text does not settle is a PWIZ-110 finding with its PWIZ-012 class, never
  invented and never a technical question to the user. Second, the criteria pass PWIZ-110's completeness check, and
  PWIZ-111's referee check, both as the successor plan reruns them (PNC-038), when the requirement, judged on its text and its new criteria, has any of PWIZ-111's four
  risk properties. Third, the criteria enter the approved plan through a successor ApprovedPlanPack version (PNC-015)
  that adds them to the requirement's acceptance_criteria. That version gets its own approval_cas_receipt bound to its
  pack hash and PlanUnit and acceptance-unit index hashes, and its PlanDiffImpactReport (EP-102) classifies the
  consuming nodes; the user's approval of the item authorizes the receipt without asking the user again only when the
  transaction verifies that the diff from the approved version adds acceptance criteria, and their derived acceptance
  units, to units with current approved items and changes nothing else, and any other change in that version needs the
  ordinary approval. Fourth, the successor version's bounded recompile (PNC-015) fixes each new rule's test target at
  its WorkGraph construction, as PNC-038 requires, and PNC-038 has bound their tests: each new rule's required tests are
  listed in the request's test_binding (generated_test_ids or reused_test_ids). A request whose four conditions are all
  met before its compile is certified leaves blocked before certification; only one still missing a condition is
  certified as deferral-blocked. The item closes only when every WorkNodeRequest drafted from its requirement, a split
  into several requests included, has bound those tests, recording the successor version, the check results and each
  request's binding receipt; until then every such request stays blocked under it, and not when the criteria are added: a
  request redrafted from the successor version, including after a restart, stays blocked under the item, now
  criteria_added (PWIZ-112), until that binding succeeds. When all four hold, the request moves from blocked to
  intake_pending; while any is missing it stays blocked. The placeholder criteria stay in the unit, never count as its
  acceptance criteria and are not rules PNC-038 binds tests for. Once approved, the criteria and their tests
  change only through a successor plan, as PNC-038 requires for any fixture or expectation. Compile certification
  accepts a blocked request as deferred under its current item, while a request drafted from a requirement whose only
  criteria are placeholders and that has no current approved item fails certification closed with a finding naming
  the requirement, as PWIZ-012's zero-incomplete gate requires. While blocked and before the successor version adds its criteria, a
  deferred requirement contributes nothing to the request's acceptance_criteria and only its placeholder acceptance units to source_acceptance_unit_ids,
  as lineage that binds no test, while every other source unit keeps its own criteria and acceptance units; the
  request's acceptance_criteria is empty only when every source unit is deferred. From the successor version on, the
  blocked request carries the requirement's new criteria so that PNC-038 can bind their tests. An Activation Decision cannot accept a scope
  that includes a blocked request or a request that depends on one; a scope without them may proceed. This unit needs a companion change, part of the one
  PNC-038 requires before any compile uses these units, made together with it, and no compile uses them until it lands: in
  Plans/plans_to_code_handoff.schema.json, a worknode_request blocker_refs field, a blocker_type for a deferral, and an
  empty acceptance_criteria allowed only while status is blocked with a current deferral item among blocker_refs; in
  Plans/prd_planning_runtime_contracts.json, the planunit_normalization, nodeseed_candidate_drafting and
  worknode_request_construction stage cards passing a row or candidate backed by a current approved item through to
  blocked drafting while still rejecting every other placeholder-only row, a worknode_request_construction step that
  writes the deferred criteria and requests the successor version, whose bounded recompile fixes the new rules' test
  targets at WorkGraph construction, issuing that version's approval_cas_receipt and
  re-pinning preflight currentness to it, an Activation Decision refusal of a scope that holds a blocked request or a request that depends on one, and a
  compile-run rule that certifies a compile whose only open requests are deferral-blocked.
gui_related: false
gui_classification_reason: Defines how compile artifacts gate WorkNode requests; no visual presentation.
depends_on: [PWIZ-112, PWIZ-110, PWIZ-111, PNC-013, PNC-015, PNC-038, PNC-014]
unblocks: []
acceptance_criteria:
  - "A WorkNodeRequest whose source units include a requirement with a current approved deferral item is drafted with status blocked naming the item, is not accepted by Executor intake and materializes no WorkNodeRecord until its criteria are written from the canonical_text, pass PWIZ-110 (and PWIZ-111 when a risk property applies), are added by a successor ApprovedPlanPack version with its own approval receipt (issued without a new user approval only when its diff adds criteria to deferred units and nothing else), and have their tests bound by PNC-038; the item closes only when every request drafted from its requirement has bound its tests, and a request redrafted from the successor version, after a restart included, stays blocked until it."
  - "The placeholder criteria never count as acceptance criteria, the criteria are written before any implementation attempt of the request, and an Activation Decision cannot accept a scope that includes a blocked request or a request that depends on one."
  - "A request drafted from a placeholder-only requirement without a current approved item fails compile certification closed with a finding naming the requirement; while blocked and before the successor version adds its criteria, a deferred requirement adds no acceptance_criteria and only its placeholder acceptance units to source_acceptance_unit_ids, binding no test, and every other source unit keeps its own."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
risk_class: weak_test_oracle
reasoning_tier: high
context_scope: worknode_test_binding
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: worknode_test_binding_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Jared, card TS-K4, 2026-11-29 19:40Z: C, Risky ones now, the rest at build time (/mnt/Cursor/share/puppet-master/2026-11-28-thin-spec-fix/card-ts-k4.json)"
preserved_exact_tokens:
  - "WorkNodeRequest creation"
  - "status blocked"
  - "user_approved_incomplete_item"
negative_constraints:
  - Do not accept, materialize or start a WorkNode from a deferred requirement before its criteria are written, checked, added through the successor version and bound as tests.
  - Do not count placeholder criteria as acceptance criteria.
  - Do not create WorkNodes, NodeSeeds or build tasks from this unit.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/Planning_Wizard.md#PWIZ-112, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-013, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-015, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-038

### PNC-042 - What A WorkNode Carries To Its Builder

A builder sees its own WorkNode and the project. It does not see the plan or the talk behind it. In the blind test of
December 22 both failed first tries came from an assignment that retold the customer's text and left one sentence out.
On a feature with 23 obligations, measured the same day, cutting the plan to each obligation's own sentence lost the names
of fields, buttons, columns and pages that 21 of them are checked by, and one obligation reached no assignment at all.
A paragraph without an acceptance item is lost as well. "The refusal is friendly and says that a coordinator can help"
stood beside a rule that every packet quoted: all six builds with the whole plan did it, and none of the eleven with a
packet. So a WorkNode carries whole PlanUnits in the source's own words and adds only what the builder cannot see. A
program lists what no WorkNode carries and what nobody checks.

```yaml
plan_unit_id: PNC-042
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  A WorkNodeRequest (PNC-013) carries its part of the plan in the source's own words and never retells it. A program
  fills every field first, from the ApprovedPlanPack and the WorkGraph. It carries a text as its place and SHA-256,
  and the builder's packet (PNC-044) prints the words that stand at that place. What the program cannot fill, it lists
  as a hole. The writer, the session that drafts the request, answers the listed holes and adds nothing else. Each
  answer is marked as the writer's, says why the source does not settle it and gives the value itself. Where behaviour
  stays as it is, that value is what the build does today. Only the source can leave a point to the builder. Where an
  answer narrows or contradicts the source, the source holds and the builder reports it. The objective names the work
  in one line and binds nothing.

  The table under this unit gives, for each field, what it holds, who fills it from what, what notices when it is
  missing or wrong, and who may change it after Approve And Build.

  The program lists nine kinds of holes:
  - an input whose empty, missing or repeated value has no stated meaning at one of its ways in, such as the empty
    number in member find --phone "";
  - two requests that touch one file or one surface and list no agreement;
  - a must-call entry that does not say what the code handles;
  - a thing this request makes for another one that none of its checks looks for;
  - a name, address or message a check looks for that the packet does not contain;
  - no file for the builder's own tests;
  - a folder in the place its unit owns, without the exact path of each file made there that neither that place nor a
    must-call list names;
  - a sentence of a carried PlanUnit that no acceptance item shows, with neither a check of its own nor a reason why it
    is only context;
  - a PlanUnit that two requests build, without the reason.

  request_carry_check is the program that lists the holes and proves a request complete. It runs at the end of
  worknode_request_construction and of check_writing (PNC-043), in final_compile_audit_repair and at Executor intake
  (H-006). It reads the plan's side from the ApprovedPlanPack itself, never from the request or its sender, in the form
  of approved_plan_index (Plans/plans_to_code_handoff.schema.json). It refuses a pack that leaves out a part of that
  form, such as the build rules of a unit, the questions, the journeys or user_sources, an amendment that stands under
  its title in a source of the plan, or the text of a project file that a must-call list names as there already. The
  title of an amendment is every line there that names a unit or a decision and whose first or second word, behind any
  marks or a number, is "amendment" or "amendments", in whatever letters. So a plain sentence that begins like that,
  such as "The amendment to PU-1 was refused.", is quoted as an amendment too. Of every other project file the program
  needs only the name. Every PlanUnit, requirement, acceptance item and decision that an entry of the pack names stands
  in the pack, except what an exclusion leaves out. No two of its sentences, PlanUnits and decisions share an id. The
  decision behind the place of a unit, behind the driver it goes without and behind a comment rule that was changed
  names that unit, one of its requirements or nobody.

  Nothing the user said is lost in a pack, and nothing is built that nobody asked for. The field user_sources names the
  sources that hold the user's own words, in the order they were said, and no other. It is refused with a source that
  holds a PlanUnit or a card. Every sentence of a source it names stands in the plan's list with its account (PWIZ-113),
  or is one of the questions the pack gives for an answer. A title changes nothing about that, not even "Amendment to".
  A number, a letter, a tick or a box of any kind in front of a sentence is listed with it or by itself, because it can
  be the answer. A dash, a star or a dot there says nothing and may be left out. Every other source of the pack is named
  by at least one place in it. Each requirement of a PlanUnit has a sentence of the user that ended in it and still
  holds, be it in a request, in the answer to a question or a card, or in a document the user gave. A decision keeps no
  requirement alive, because it only answers a wish. Two requirements need no wish, because a standing rule demands
  them. PWIZ-134 is the only requirement of the setup unit and PWIZ-117 that of the driver unit, and by that a program
  knows these units.

  A program that cuts a pack down to one feature keeps only the names that stand in the cut pack. It leaves out an entry
  that has none left, because an empty list binds the whole product. It keeps a message whole or leaves it out. A
  sentence of such a message that only another feature builds binds nothing in the cut pack, with the reason "Another
  feature builds it." A source that no place names any more is left out as well.

  In the same way the program first holds each request to its own form, worknode_request in the same file. A finding
  keeps the request in request_draft and goes to the writer, or to planning when the plan itself lacks the answer. A
  request passes only when all of this holds, and each point is asked of everything the packet prints and of everything
  the request builds, never of one kind of entry alone:
  1. The text at every place that the pack or the request names still has its SHA-256, and the request was drafted from
     a version of the plan that the pack lists as approved. After a change of the plan (PNC-015) a request that the new
     version leaves as it was keeps its version and its accepted checks. A new version leaves each earlier text at its
     place and adds its own behind it or in a source of its own.
  2. Every PlanUnit the request draws on stands in it whole: title, reasons and every paragraph. It draws on each unit
     it builds, each unit it quotes from, and each unit that an amendment in it changes. From the user's words it is the
     whole paragraph, list or table around a sentence the plan ties to one of the request's requirements (PWIZ-113), and
     no other paragraph. A line that ends in a colon is one paragraph with all that stands deeper behind it, be it list
     entries, table rows, quoted lines, code or indented lines, also when blank lines part them. So is a list entry with
     all that stands deeper behind it. What marks a list entry is a hyphen, a star, a plus, a short or long dash or a
     middle dot, each with a blank behind it, a bullet, an empty, ticked or crossed box (☐, ☑, ☒), a tick, a number with
     a point or a bracket, a single letter with a bracket, or the bar of a table row. Blank lines inside a block of code
     part nothing. Where no line with a colon introduces them, entries that stand apart are paragraphs of their own,
     like the answers of an interview. An answer comes with its question wherever it is quoted, because "No." alone
     tells a builder nothing. A message that answers several questions comes with all of them. And every text comes with
     its later amendments and with what replaced it, also where only a part of it stands in the packet to explain a
     term, or where it is listed as not built here. What the request neither builds nor needs for one of its own texts
     stands in no packet, be it a PlanUnit, an amendment, a question or a paragraph beside one that it needs.
     Each sentence of the user and of a PlanUnit that stands in the packet has one account, and no other sentence has
     one here. What stands there only behind an id in not_built_here has the reason of that entry as its account. A
     sentence the plan never listed goes back to planning. A sentence of the user has the account the plan gives it:
     built here, with the acceptance item it ended in; built by another request, with that request's id; the definition
     of a term; taken back, with the place of the words that replaced it, which stand in the packet too; or binding
     nothing, with the reason the plan recorded. Only what the user said later, in numbered sentences, changes or
     replaces words of the user: a later place in the same source, or a source further down in user_sources. A sentence
     of the plan gives way to any text of the plan or the user, wherever that stands, as long as the replacements do not
     lead back to it. A program numbers the sentences of a carried PlanUnit in the same way. Each of them is shown by an
     acceptance item, is built by another request, is taken back, has a check of its own in done_when, or is listed as
     context with a reason.
  3. Every acceptance item held here belongs to one of its PlanUnits. Every other item of those PlanUnits, and every
     journey that crosses them (PWIZ-114), stands in not_built_here with the request that holds it.
     Across the WorkGraph three lists are empty: the items held by no request or by two, the sentences that no request
     builds for each requirement they are tied to, and the names in quotation or code marks in those sections and
     paragraphs that stand in no packet.
  4. Every defined term that stands anywhere in the packet comes with its full definition: the whole paragraph, list
     entry or table row that defines it, with all that stands deeper behind an entry, from every place where the plan
     defines it. That is so in a card nobody was asked about, behind an id in not_built_here and in a reason of the
     writer too. A term is explained by nothing else, and only where the packet uses it. The packet uses a term where
     its words stand as whole words behind each other, the last one with at most two more letters, such as "values" for
     Value; "page" does not use Age. A word in another form allows the definition and does not demand it, such as
     "deliveries" for Delivery. Both have the same beginning then, of at least three letters, and at most three letters
     are left behind it on either side. A shorter term is that beginning as a whole. So is an abbreviation in capital
     letters, such as "ID" for IDs. A straight and a curly apostrophe count as one sign, and so do a plain hyphen and
     one that holds a line together, wherever the program looks for a term, for a name that a card has or for words of
     the plan. What a check looks for and the names of functions and files count letter for letter.
  5. What requests share stands in each of them, and in no other, with the same value and one owner, and an input two
     of them read has the same meaning in both. When a later one changes a file of an earlier one, what they share also
     names the acceptance item of the earlier one that has to keep holding. The item it names is held by one of them,
     and its words stand in the packet of each. A PlanUnit in two requests stands in both with one reason.
  6. Every file, also each one in implementation_surfaces, is an exact path, never a folder or a pattern. A surface
     there that is no file has one spelling, so that two requests write it alike: its kind in small letters, a colon,
     one blank and its name without quotation or code marks, as in "table: trips". Behind a kind, a file, a pattern or a
     place in a folder of the project is refused, also when other words stand around it, as in "function: main in
     src/start.py", because a file has its path alone as its spelling. A file lies in its unit's own place (PWIZ-118) or
     holds the builder's own tests. A file the plan names in that place is in the project already or in the list of a
     request. Requests that may run at the same time change no file in common. PNC-016 says what sets an order, and
     Plans/Planning_Wizard.md#PWIZ-156 what may be the cause of one.
  7. Every must-call name exists in its file, or an earlier request or this one makes it, may change that file and has
     the name in its own packet. Where the plan names the PlanUnit that makes it, the entry names the request that
     builds that unit.
  8. Nothing is stated twice: the request has one id that no other request has, each text has one passage, each input has
     one row for each way in, each term has one entry for each place that defines it, and each agreement, function and
     check has one entry. So one request cannot say two things about one input.
  9. The request adds nothing to the plan. Every answer of the writer fits a listed hole and is marked as the writer's,
     and no hole is left. A request builds nothing that the plan excludes for it, be it an item, a journey, a sentence,
     a PlanUnit, a requirement, a file, a folder or a document. not_built_here lists it with the plan's reason, and what
     another request holds with that request, and nothing else. Each check belongs to an item held here. Every place,
     wall, document, silencing switch, heavier test, recording recipe, driver and decision among its build rules is one
     the plan gives one of its units, and none that the plan gives them is missing. Its owner_refs name its units, its
     contracts and the sources that hold these. Every rule fixture and reused test among the build rules is one its
     test_binding lists, because the compile binds those (PNC-038). Every PlanUnit, decision, acceptance item and
     earlier request it names exists, and no request waits for itself.

  A packet never gets a whole list of the plan. It gets the entries that name its own units or requirements, and those
  that name none because they bind the whole product, such as "no packages from outside". The carried text of one
  packet stays under 60,000 characters. A feature gets a second WorkNode only where one builder cannot hold it, at the
  latest when its packet would be longer than that.

  One WorkNode builds a PlanUnit. Only a unit that is too much for one builder is split, between its acceptance items,
  and each item keeps one holder. The writer gives the reason in unit_splits, and request_carry_check prints every split
  with its reason in its answer. Both packets carry the unit whole, and each names the items the other one builds.

  One WorkNode builds units of one feature. So its units have the feature, the feature folder and the map entry in
  common, and with the whole project the document rule and the comment rule. A pack is refused in which two units of one
  feature have two feature folders or two map entries, or any two units different document rules or comment rules. With
  or without a slash at its end it is the same feature folder. A unit whose files lie outside the feature folder stands
  in a request of its own. Three build rules can differ between two of its units: the decision behind a place without a
  layout, the recording recipe and the driver. Where they differ, that field lists the value of each unit. Places,
  walls, documents, silencing switches and heavier tests are lists anyway and hold those of all its units.

  A card nobody was asked about (PNC-041) goes along in context_records, as context only. No field of the request rests
  on it: it is no decision, no check looks for a name that only the card has, and no other word of the request repeats
  one, be it in an answer of the writer, in its reason, in the objective or in a command. The program knows such a name
  by the marks around it, in the card or in the request: single or double quotation marks, straight or curved, or code
  marks. A name of several words that the card marks counts without marks too, and in capital and small letters alike. A
  name of one word may be an ordinary word, such as Read. It counts in marks, or in the letters of the card where it
  does not begin a sentence. A card recorded as already settled does not go along; the words that settle it do, among
  the decisions.

  Not held by a program: that a stated meaning is right, that the item a sentence names really shows it, that a sentence
  called context is no duty, that no used term lacks a definition, also one that stands there only in another form, such
  as "duties" for Duty, that no word of the request repeats a name of a card that neither of them marks, that two
  different fields agree, that no decision demands something that no acceptance item shows, that one builder could not
  hold a feature that has a second WorkNode, and that of two requests that may run at the same time neither changes what
  the other one does. The session that accepts the checks reads for all nine (PNC-043). Nor does a program see that a
  wait has a cause; independent candidate review reads for that (PNC-016). Held by nothing before the builds are joined:
  a name two builders share and nobody listed.

  Plan review looks for what a pack can hide from the program (PWIZ-113): a source left out of user_sources although a
  decision, an amendment, a definition or a replacement quotes the user from it, messages in the wrong order, a wish
  listed as a question, one number for more than one sentence, a second paragraph of a list entry or a definition that
  stands flush and so counts as a paragraph of its own, and a wish about how everything is built that became a decision
  for some units only or none at all.

  The stored row of a request (worknode_request in Plans/storage_value_registry.json) has a closed list of fields and
  holds none of those under carried. Its next version names the request artifact and its SHA-256, and its migration
  rule keeps Executor intake from accepting a request before that version exists.
gui_related: false
gui_classification_reason: Defines what a compile artifact carries to its builder; no visual presentation.
depends_on: [PNC-012, PNC-013, PNC-015, PNC-016, PWIZ-110, PWIZ-113, PWIZ-118, PWIZ-130, PNC-014, PWIZ-014]
unblocks: [PNC-043, PNC-044]
acceptance_criteria:
  - "A request that retells is refused: a changed carried text, a sentence of the user's words without an account, an answer without its question, a text without its later amendment, or a defined term without its definition each keeps it in request_draft, and the same request with only that fault mended passes."
  - "A plan section says in one sentence what a save does and in the next that the form sends the field \"phone_number\". A request that carries only the first sentence is refused and the lost name is listed; with the whole section it passes. An obligation that no request holds is listed by its id."
  - "A PlanUnit says that a household that owes more than 60 pounds orders nothing more, and in its next paragraph that the refusal is friendly and says that a coordinator can help. A request that quotes only the rule is refused, and the paragraph is named. With the whole unit it is refused until the second paragraph has a check or a reason why it is only context."
  - "The plan's list of words says under Value that a tool for which nobody has entered a value has none, which is not the same as a value of nothing. A request that carries a text with the word value is refused without this entry of the list, and also with its first sentence alone. A word the plan defines in two places needs both, and a text the plan does not mark as its definition is refused. A word in the reason why a sentence is only context or binds nothing needs its definition too. Where a paragraph stands deeper behind the entry, the entry without it is refused, and a flush paragraph behind it is refused as no part of the definition."
  - "A defined word that stands only in a card nobody was asked about, behind a decision or a requirement listed as not built here, or in a reason of the writer is refused without its definition and passes with it. So does one that a line break parts in the text. The definition of Entry passes beside a text that says entries, and a request without it passes too. A text that says values is refused without the definition of Value. One that says page neither needs the definition of Age nor may bring it. The definition of a word the packet does not use is refused."
  - "The user writes \"Each of them writes down three things:\" and a list with a blank line between its entries. A request that carries only the entries is refused, and passes with the whole list. The same holds for a list right behind that line, for a list with any other of the marks above, for quoted lines and for code. A paragraph of another request behind that list is refused. Half a block of code is refused too, also where a blank line parts it. In an interview without such a line each answer passes by itself, and the answer another request builds is refused beside it."
  - "A packet with a PlanUnit another request builds is refused by that passage, also when it stands in one passage with a unit of its own, has its later amendment beside it, or defines a word nothing else in the packet uses. Without it the packet passes. Where a text of the packet uses a word that unit defines and the unit was amended later, the whole unit and its amendment stand in the packet, and it passes."
  - "A PlanUnit in two requests is refused until both give the same reason, carry it whole and name the acceptance items the other one builds."
  - "A card nobody was asked about, unless it is recorded as already settled, stands as context in every request that builds a unit it cites, and in no other. A request that carries it as a decision is refused. So is one with a name marked as the plan's that stands only in such a card or in words that were taken back; it passes when a text that still holds has the name."
  - "A check that looks for a label only such a card has is refused, also when an answer of the writer has the label too. So is every answer of the writer with such a label in marks, be it an agreement, the meaning of an input, what a function handles, an expected result or a reason, and so is every field of the request that repeats a label of two words the card has in marks, in capital or small letters, the objective and a command included. A label of one word, such as Blank, is refused in marks, and in the card's letters in the middle of a sentence. The ordinary word blank passes. All of them pass when the user's words, the plan, an acceptance item or a file of the project has the label."
  - "Every field is filled by the program with the place it came from, or is an answer of the writer to a hole the program listed, marked and with its reason; an answer to no listed hole is refused."
  - "A decision that names no unit and no requirement, such as no packages from outside, stands in every packet. One that names only other units stands in none."
  - "A wish of the user is not lost between two requests: one that says another builds it is refused unless that other one carries the wish's words and holds an item for its requirement."
  - "Two requests that change one file are refused while their order is soft, parallel_ok or only one to complete. They pass when the later one starts only after the earlier one is complete and their agreement names the item that has to keep holding, where that file cannot be divided or another cause of PWIZ-156 sets the order. Without such a cause a file that can be divided goes back to planning (PNC-016). An agreement that names an item nobody has, or one that only a third request holds, is refused in both. A defined word that stands only in the item it names needs its definition in both packets."
  - "A unit whose place is a folder gives a hole until the writer names each new file there by its exact path. A request that lists the folder itself, or a file outside the place, is refused, in a new product too."
  - "A request is refused when its implementation_surfaces name a file outside its unit's place, be it one of the project, of another unit or one nobody planned, or a folder or a pattern. The same file, folder or pattern behind a kind, as in module: src/session.ts or function: main in src/session.ts, is refused too, and so is a surface in another spelling, as in table:trips or with its name in quotation marks. A file of that place, its own test file and a surface that says its kind, such as page: /me, pass."
  - "A file the plan names in a unit's place that is not in the project and in no request is refused by its path. A unit that only proves something the project has passes with no file to change."
  - "The answer \"Yes.\" carried as a decision is refused without its question and passes with it. One message with the answers to three questions passes with all three and is refused without one of them."
  - "A sentence that a later one replaced is refused while the request still builds it, and passes once its account says taken back and names the place of the new words. An amendment that only adds takes no sentence back."
  - "A sentence of a PlanUnit that a decision higher up in the same document replaced passes. Two sentences of the plan that replace each other are refused."
  - "A wish of the user whose account names itself, an earlier sentence, an older message, a PlanUnit, a decision or a list of words of the planner, a card or the question as the words that replaced it is refused, and so are two wishes that replace each other. One that names a later sentence, a later message or an answer of the user passes."
  - "A pack is refused by the name of the source when user_sources leaves out one that holds a wish or an answer, or names one that nobody has or that holds a PlanUnit or a card. With the user's own sources in it, and no others, it passes."
  - "A pack whose decision names a PlanUnit the pack does not have is refused by that name, and passes once the decision names only what stands there. The same holds for the names in an exclusion, a journey, an input, a card, a must-call entry and a sentence, and for the decision behind a unit's place, behind the driver it goes without and behind a changed comment rule. Such a decision that names only another unit is refused. One that names the unit, a requirement of it or nobody passes."
  - "A request is refused when its card names a recording recipe the plan does not give the unit, leaves out the one the plan gives, or names a rule fixture or a reused test that its test_binding does not list. With the plan's recipe and the tests of its test_binding it passes. A silencing switch the plan does not give and an owner that is none of its units, contracts and their sources are refused in the same way. A pack that does not say whether a unit has a recording recipe is refused."
  - "One request that builds two screen units passes when its card lists the recipe of each, and is refused by the name of the unit whose recipe is missing. The same holds for two drivers and for two decisions behind their places. A third value that no unit has is refused. A pack is refused by the name of the rule when it gives two units of one project different comment rules or document rules, or two units of one feature different map entries or two feature folders. Two features have a map entry and a folder each. A feature with one unit in its feature folder and one whose files lie outside it passes in two requests, and is refused in one."
  - "A request drafted from a plan version the pack does not list is refused, also when every request of the WorkGraph names that version. After a change of the plan a request it leaves as it was passes under the earlier version, beside one drafted from the new version. One whose PlanUnit was amended is refused until it carries the amendment. A new version that puts its own text in front of an earlier one is refused by the name of that source, and passes with its text behind it."
  - "A pack that has only the names of the project's files passes while no must-call list names one of them as there already. With such an entry it is refused by the name of that file until it holds the file's text."
  - "A request that explains a term with a definition the user amended later is refused without that amendment and passes with it. The same holds for a definition that is a part of an amended PlanUnit or decision, and for a wish that a later message changes or takes back, whether it is listed as not built here or stands in one paragraph with a definition."
  - "A pack is refused when a source of the plan holds an amendment of a PlanUnit under the title Amendment to PU-1 and its amendments leave it out, also with the title in stars, in small letters or right above the text. So it is under Second amendment to PU-1, Amendments to PU-1, Amendment: PU-1 and Amendment PU-1, and with the plain sentence The amendment to PU-1 was refused. With the entry it passes. A line that has the word further back, such as The second amendment to PU-1, needs no entry."
  - "A pack is refused by the words nobody listed while one sentence of a message of the user has no account, be it the second one of a paragraph, the last one under a title or an entry of a list, and passes once each has one. In a pack cut down to one feature a sentence that only another feature builds passes with the reason that another feature builds it. A pack without that message passes, and one that still holds its text while nothing names it is refused by the name of that source."
  - "The user answers \"Thanks. 25. Good night.\" The pack is refused by \"25.\" while only the other two sentences are listed, and passes with all three. An answer that is only 👍 is refused in the same way. Of \"20. Closed ones too\", \"☑ Closed ones too\", \"☐ Closed ones too\" and \"[ ] Closed ones too\" the words alone are refused, and each passes with its number or its box. \"- Closed ones too\" passes with the words alone."
  - "The plan explains Helper's log with a straight apostrophe and the user writes it with a curly one. The request is refused without the definition and passes with it. The same holds the other way round, and for Check-in with a plain hyphen and with one that holds a line together. The name of a card nobody was asked about, such as Pick-up, is refused in either spelling, and passes when the user or the plan says it in either spelling."
  - "Two units of one feature pass when one names its feature folder src/visits and the other src/visits/, and so do requests that write it the other way round. Two different folders are refused."
  - "The user asks for an import and later says: no import at all. A pack in which a PlanUnit still has the requirement of the import is refused by the name of the unit and the requirement, also when a decision names that requirement. It passes without that unit, and with it when another sentence of the user that still holds asks for the import, be it in a message, an answer or a document the user gave."
  - "A pack without the build rules of a unit, the questions or the journeys is refused by the name of what it leaves out. A request that leaves out a field of its form, leaves one empty that needs content, or has one the form does not know is refused by the name of that field. Of two requests with one id both are read, and the double id is a finding of its own."
  - "One request that builds two units passes when one unit calls what the other makes: its must-call entry names the request itself, the file stands in its list and the name in its packet. A request that builds only the calling unit and names itself as the maker is refused."
  - "A request is refused when its own test is a file the plan names as the place of another unit or in a must-call list, and in a project without tests when it is any file that is there already. A new test file beside the code of another unit passes."
  - "A request is refused when not_built_here lists an item or a journey it holds, or a wish, a PlanUnit or a requirement it builds, even when the plan excludes it, an unknown item, or an exclusion of the plan with another reason, and when it changes a file outside its unit's place, names a PlanUnit nobody planned, or passes an answer of the writer off as the program's. A wish that the plan excludes for one unit only is built by the request of another unit without a finding."
  - "Every name, data shape and order of events two requests share has one owner and the same value in both, every file in write_set_candidates is an exact path, and the builder's own tests have a file there. A request that carries what only two others share is refused."
  - "A plan that is silent on member find --phone \"\" gives a hole, and the request passes once the writer has answered it. A second row that gives a missing phone another meaning is refused."
  - "The request keeps places and SHA-256 values, and the packet prints the words themselves."
validation_surfaces:
  - python3 scripts/pm-prd-planning-runtime-validate.py
  - python3 scripts/pm-plan-index.py validate
risk_class: source_words_lost_before_the_builder
reasoning_tier: high
context_scope: worknode_request_construction
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/plans_to_code_handoff.schema.json, scripts/pm-prd-planning-runtime-validate.py, scripts/pm_request_carry_check.py, scripts/pm_request_carry_examples.py]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Program order lanes2022/UNIT.md, 2026-12-22, point 1 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/lanes2022/UNIT.md)"
  - "Website rehearsal, gaps G-01, G-02, G-08, G-13 and G-43 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/website2016/gaps.json)"
  - "Blind test of 2026-12-22, jobs E1 and H1 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/blind2014/results/two-arms.json)"
  - "Thirteen judged drafts, 2026-12-08: most confirmed faults came from the packet a program made (/mnt/Cursor/share/puppet-master/2026-12-03-worknodes/newformat/RESULT-sol.md)"
  - "One feature with 23 obligations in a plan of 13,434 words, measured 2026-12-22: 21 are checked through names outside their own sentence, one went to no assignment (pm-mail 1222095242-9dc6)"
  - "Website run of 2026-12-22: eleven packets that each held the plan's whole lists of decisions, operations and data shapes had 85,661 to 158,349 characters (pm-mail 1222114405-0f60)"
  - "The same run: no builder was told the confirmed choices, the assumptions and the journeys, and some read the answer \"No.\" without its question (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/lanes2022/chain/KILN-TABLE.md)"
  - "Writers' test of 2026-12-22, eight texts and 16 drafts a form: right first builds were level at 14 each, retold drafts changed 2 of 150 duties and carried ones none, one builder built work of another assignment that stood in its passage, and 5 of 10 carried packets missed a later amendment (pm-mail 1222122635-b682 and 1222122646-a707)"
  - "Builds of two large plans, 2026-12-22: the friendly refusal came out right in 6 of 6 builds with the whole plan and in 0 of 11 with a packet, the tool without an entered value in 6 of 6 and in 1 of 7 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/large2022/lost-in-the-cut-W1.json and /mnt/Cursor/PM-Experiments/worknode-integration/handoff/large2022/lost-in-the-cut-F1.json, pm-mail 1222131600-5df0)"
  - "Ten rules from 36 builds of 2026-12-22, rules 1 to 8 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/lanes2022/WRITER-RULES.md)"
  - "Eight judged pairs of writers, 2026-12-22: no file for the builder's own tests, the empty search value, a draft that contradicts itself (pm-mail 1222093242-d0e6)"
  - "First reading of the plan stack, 2026-12-23, points H1 to H5, M1, M3, M4, M7 and M8 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/panel-1/RULINGS-worknode.md)"
  - "Second reading of the plan stack, 2026-12-23, points 1 to 8 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/panel-2/RULINGS-programs.md)"
  - "Third reading of the plan stack, 2026-12-23, points P1 to P5 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/panel-3/RULINGS.md)"
  - "Order for the next plan change, 2026-12-23: every name in the pack is in the pack, and what the second reading left for later (pm-mail 1223151122-da96, /mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/next-plan-change.md, part B, point 4)"
  - "Order for the program that prints the packet, 2026-12-23: what a check of every value of a request let pass while that order was written (pm-mail 1223170814-1a9f and 1223172112-d0f6)"
  - "First reading of plan change B, 2026-12-23, points H1 to H5, M1 to M4 and the low ones (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/change-b/read-1/RULINGS-programs.md)"
  - "Second reading of plan change B, 2026-12-23, points 1 to 12 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/change-b/read-2/RULINGS-2.md)"
  - "Third reading of plan change B, 2026-12-24, rulings 1 to 5 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/change-b/read-3/RULINGS-3.md)"
  - "Jam plan, 2026-12-23: the user's thirteen answers stand in one list with blank lines, and each binds other parts, so a list is one paragraph only behind a line that introduces it (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/lanes2022/chain)"
preserved_exact_tokens:
  - "request_carry_check"
  - "not_built_here"
  - "built here"
negative_constraints:
  - Do not retell, shorten or merge a carried text in the request or in the packet.
  - Do not let the writer fill a field the program can fill.
  - Do not create WorkNodes, NodeSeeds or build tasks from this unit.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Planning_Wizard.md]
```

"New plan version" below means a successor ApprovedPlanPack under PNC-015. "Acceptor" means the session that accepts
checks (PNC-043); its yes stands in the check_acceptance_receipt and needs no new plan version.

| Field | What it holds | Who fills it, from what | What notices when it is missing or wrong | Who may change it after approval |
|---|---|---|---|---|
| `user_sources` of the approved_plan_index | The sources that hold the user's own words, in the order they were said, each with all its sentences in the plan's list | Program, from the messages, answers and approvals of the plan pack | One that is unknown, holds a PlanUnit or a card or has a sentence nobody listed, and one left out although a wish or an answer in it is listed: `request_carry_check`. One that only a decision, an amendment, a definition or a replacement quotes, and a wrong order: plan review (PWIZ-113) | New plan version |
| `request_id` | The request's own id. A redraft keeps it, and `worknode_ref` in its `unit_stage_card` repeats it. | Program | Schema; a second id: `request_carry_check` | Nobody |
| `carried.passages` | Every PlanUnit it draws on, whole, the whole paragraphs of the user's words behind its requirements, the questions to each answer among them and every later amendment to a text the packet prints, each with place and SHA-256; for each sentence, its account, for one that was taken back the place of what replaced it | Program, from the pack (PWIZ-113); the writer for a sentence of a PlanUnit that no acceptance item shows | `request_carry_check`; a duty called context: the acceptor | New plan version; the writer's accounts: the acceptor |
| `carried.terms` | For each defined term that stands in the packet: the source's own full definition | Program, from the sentences the plan marks as definitions (PWIZ-113) | `request_carry_check`; a used term nobody defined: the acceptor | New plan version |
| `source_acceptance_unit_ids`, `acceptance_criteria` | The acceptance items it holds, all four parts unchanged | Program, from the PlanUnit's `acceptance_item_refs` (PDS-003) | `request_carry_check` | New plan version |
| `carried.decisions` | Decisions, recorded assumptions (PWIZ-012) and contracts (PWIZ-110) that name its units or requirements, or name none and bind the whole product, the words that settle a card about one of its units (PNC-041), and each PlanUnit without an acceptance item that names one of its requirements (PDS-003), whole and in their own words | Program, from the pack | `request_carry_check` | New plan version |
| `carried.input_meanings` | For each input at each way in (form, import, call, file): what an empty, a missing and a repeated value mean | Program, from the operation's contract (PWIZ-110); the writer where the contract is silent | A missing row: `request_carry_check`. A wrong one: the acceptor | The contract's rows: new plan version. The writer's: the acceptor |
| `carried.must_call` | The code it must call, there already, made by an earlier request or made here: name, file, what it handles and what it leaves to the caller | Program: name and file, from the PlanUnit's `must_call` (PDS-003, PWIZ-130). Writer: what it handles, read from that file where it is there already | `request_carry_check` finds the name in the file, or in the packet of the request that makes it; after the build the must-call check of PG-062 | As PWIZ-130 says |
| `carried.agreements` | What it shares with another request, or only with its own check: the exact name, data shape or order of events, the one request that owns it and those that use it, none when only the check does. Over a file that a later request changes too, `keeps_acceptance_item_ref` names the item that has to keep holding | Program, word for word from interface bindings (PWIZ-110) and later units' must-call lists; the writer for what the plan leaves open, such as field names and element ids | Two sides that differ, an entry that only other requests share, a file changed later without that item, an item none of them holds, and words marked as the plan's that stand in no text that still holds: `request_carry_check`. A shared name nobody listed: only the joined build | The plan's: new plan version. The writer's: the acceptor, in every request that names it at once |
| `write_set_candidates` | The files it may create or change, each by its exact path; no directory and no pattern | Program, from implementation_surface_mapping and the place in `feature_folder`; the writer for new files in a folder | A pattern: schema. A folder, a file outside the place, and one that two requests change side by side: `request_carry_check`. After the build H-010 | The acceptor (PNC-044); outside that place also a new plan version |
| `implementation_surfaces` | What its work touches: each file it changes or proves, by its exact path, and any other surface it shares with another request, by its kind and its name, such as `table: trips` | Program, from implementation_surface_mapping | A folder, a pattern, a kind in another spelling or a name in quotation or code marks: schema and `request_carry_check`. A file outside the place or behind a kind: `request_carry_check`. A shared page or table nobody listed, or one of another part: only the joined build | As `write_set_candidates` |
| `carried.new_files` | For each folder of its place: the exact path of each file it makes there that neither that place nor a must-call list names, besides its own tests; each also stands in `write_set_candidates`. None where it makes none. | Writer | `request_carry_check` | The acceptor |
| `ordering` | The requests it waits for and with what effect (PNC-016), and in `ordering_reason` the function, the promise, the standing rule or the one file that cannot be divided, or for a wait only to complete the check or the journey, that is the cause (PWIZ-156) | Program, from the plan and the WorkGraph | Two requests that change one file without an order: `request_carry_check`. A wait without a cause: independent candidate review | Follows the WorkGraph |
| `read_set` | The files to read first: those of its must-call list that it does not make itself, and the ones it changes that exist already | Program | `request_carry_check` | Free: a builder may read more, and the run records it (PNC-044) |
| `carried.own_tests` | The files for the builder's own tests, which also stand in `write_set_candidates`. A test never goes into a product file. | Program, from the project's test layout (test_repository_discovery); the writer when the project has none | `request_carry_check`, also for a file the plan names as the place of another unit or in a must-call list, and in a project without tests for every file that is there already. A test inside another product file: only a reviewer | The acceptor |
| `carried.check_looks_for` | For the check of each item, every address, label, message, id, command and value it looks for | The check's writer (PNC-043) | An item without an entry once the checks are written, an entry for an item it does not hold, and a name that the packet does not contain or that only an unasked card has: `request_carry_check`. Something the check looks for and does not list: the acceptor | The acceptor, together with the check |
| `carried.done_when` | Done conditions, each a command and its expected result: for what it makes for another request and none of its checks looks for, and for a sentence of a PlanUnit that no acceptance item shows | Writer | `request_carry_check` | The acceptor |
| `carried.not_built_here` | The acceptance items of its PlanUnits and the journeys across them that another request holds, with that request's id, and each thing the plan excludes, with its reason, unless it names only other units or requirements | Program, from the WorkGraph | `request_carry_check` | Follows the WorkGraph |
| `carried.unit_splits` | For each of its PlanUnits that another request builds too: the requests and why one builder cannot hold it | Program: the unit and the requests, from the WorkGraph. Writer: the reason | `request_carry_check`; a weak reason: the acceptor | The acceptor, in every request of the split at once |
| `carried.context_records` | Each card nobody was asked about that cites one of its PlanUnits, without the already settled ones (PNC-041): decision id, card version, the cited units and the place of its question, options and suggested answer | Program, from the pack | `request_carry_check` | New plan version |
| `feature_folder`, `unit_stage_card` | The build rules of its units: their place (PWIZ-118), which is the feature folder with the walls, or where no layout applies the files and the folders in `paths`, a folder with a slash at its end, with the decision behind it in `decision_ref`; driver and map entry (PWIZ-117), the silencing switches of the plan (PWIZ-119), heavier tests (PWIZ-120), comment rule and documents (PWIZ-121). Where its units have different decisions or drivers, `decision_ref` and `driver` list each of them | Program, from the plan | A missing field: schema. An entry of the plan that is left out or changed, and a place, wall, document, silencing switch, heavier test, driver or decision the plan does not have: `request_carry_check`. Two values where the units have one in common: `request_carry_check`, before any request. A rule the plan forgot: the Auditor | New plan version; a switch approved during the build stands in its approval (PWIZ-119), never here |
| `document_rule_ref`, `recording_recipe_ref`, `rule_fixture_refs` and `reused_oracle_refs` in `unit_stage_card` | The document rule of the project (PWIZ-121), the recording recipe of a unit with screen work, of several such units each one as a list (PWIZ-124), and the rule fixtures and the project's own tests that its `test_binding` lists (PNC-038) | Program, from the plan and from the test binding | A rule or a recipe that differs from the plan, and a fixture or test that the test binding does not list: `request_carry_check`. Whether the test binding lists the right ones: PNC-038 | New plan version; what the compile binds: PNC-038 |
| `plan_versions` of the approved_plan_index, `plan_snapshot_ref` in `unit_stage_card` | The approved versions of the plan pack, the oldest first and the present one last (PNC-015), and the one of them the request was drafted from | Program, from the pack and the approval_cas_receipt of each version | A version the pack does not list: `request_carry_check`. A request that no longer says what the present version says: `request_carry_check`, by the text, item, decision or rule that differs | New plan version |

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md#PNC-012, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-013, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-015, ContractName:Plans/Planning_Wizard.md#PWIZ-110, ContractName:Plans/Planning_Wizard.md#PWIZ-113, ContractName:Plans/Planning_Wizard.md#PWIZ-118, ContractName:Plans/Planning_Wizard.md#PWIZ-130

### PNC-043 - Checks Are Written And Accepted Before The First Builder Starts

The plan wants one check per acceptance item, accepted by a session that did not write it (PWIZ-124). This unit gives
that work its two stages, its record, and its way back when something is refused.

```yaml
plan_unit_id: PNC-043
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  Two compile stages stand between worknode_request_construction and final_compile_audit_repair (PNC-011).

  check_writing. One session writes the one check of each acceptance item the requests hold, journeys included
  (PWIZ-124), and the one of each done condition (PNC-042). It works from the packets (PNC-044) and never takes an
  expected result from code or from an observed outcome. It lists in check_looks_for everything a check looks for. It
  may be the session that wrote the requests. It never builds one of them.

  check_acceptance. Another session, the acceptor, reads the checks of a feature together with their requests. It wrote
  none of them and builds none of the feature's units. For each check it answers five questions with yes or no and a
  reason:
  1. Does the check perform the item's Action through the real surface?
  2. Does it take the item's Second look?
  3. Does every expected result come from the item, and none from code or an observed outcome?
  4. Is there a broken build it would fail on, and which one?
  5. Does everything the packet says about this item agree: the source's words, the writer's answers and what the check
     expects? Two places that say different things are a no, even when the check follows one of them.
  In the same turn it accepts or refuses each answer the writer gave in a request (PNC-042) and each silencing switch
  (PWIZ-119). An answer that makes a choice about the product is a no, whatever reason stands beside it, and goes to
  planning (Plans/Planning_Wizard.md#PWIZ-110). An answer a user can only notice, such as what an empty input means or
  the words of a label, can get a yes, because the summary of the feature lists it with its reason
  (Plans/Automated_Testing_System.md#ATS-404). A reason that calls a sentence context although a user could see whether
  the product does it is a no. No builder starts before the acceptor has said yes to every check of the feature.

  The yes covers what the check says. The run on the unchanged build that EP-3102 wants, a failure for the right
  reason or a pass with a failing broken copy, comes before the check's unit is built. With it the check passes on a
  throwaway version that does only what the item says, and fails on a broken copy of that version. The session that
  wrote the check makes both. A check that no right build can pass fails on the unchanged build too, so that failure
  alone proves nothing. The yes and this first run together make the check accepted under PWIZ-124. So a check that
  needs a driver nobody has proved yet gets its yes with the others and its first run after the driver unit. A driver
  unit holds only the driver's own items (PWIZ-117). No journey crosses it, and a journey gets its first run after the
  driver unit and before the first unit it crosses.

  A done condition is a check in all of this. It is written, accepted, run once before its unit is built and again on
  the final build, and one that fails keeps the WorkNode open. Its expected result stands in for the item and names
  everything the condition looks for. It has no Second look, so the second question falls away. A rule test (PNC-038)
  gets the same yes, and the receipt keeps the one command that runs it.

  A refusal says which question failed and what the check must do instead, in the item's words. It goes to the one
  stage that can mend it: a wrong check to check_writing, a missing or wrong answer in a request to
  worknode_request_construction, and an item that no surface can show or that contradicts another one to planning as a
  PWIZ-110 finding. Only what was refused goes back. After two refusals for one kind of mistake PWIZ-132 applies.

  The check_acceptance_receipt records, for each check, the acceptance item, the done condition or the rule test it is
  for, the SHA-256 of the check and of its request, the answers with their reasons, who wrote the check, who accepted it
  and when, and later its first run. Executor intake (H-006) refuses a request when a check has no yes for the present
  SHA-256 values. Dispatch (H-009) refuses it while a first run is missing, and it refuses a builder who wrote or
  accepted a check of the feature. A check or a request that changes needs a new yes, and the acceptor's yes to that
  change writes it.

  A journey is carried by the request that completes last among those it crosses, and request_carry_check refuses it
  anywhere else. When no order says which one that is, WorkGraph construction adds the others to the holder's
  required_before_completion: the holder waits for them to complete, not to start. A feature in more than one request
  without a journey that crosses them is refused too. The journey counts only on the joined build (PWIZ-114). When it
  fails there, the Verifier who replayed it (PWIZ-125) names one request in the finding: the one that holds the item of
  the failing step, or, when both sides keep their items and still do not fit together, the owner of the agreement
  between them. When the Verifier cannot tell, the Overseer names it from the evidence. That WorkNode is opened again
  for a repair attempt (H-015) with the finding as its brief. Then the build is joined again, and the journey is
  replayed from its first step.

  In every repair the accepted checks of the repaired WorkNode run again, and so do those of each WorkNode already built
  on it. A WorkNode whose checks pass stays as it is, and that run is the record that the repair left it whole. A
  WorkNode with a failing check is opened for a repair of its own.
  A WorkNode that still waits for the repaired one starts when the repaired one's accepted checks pass again
  and, where a review finding asked for the repair, the confirmer of PWIZ-129, or the re-audit of a small feature, has
  answered for it as PWIZ-129 says. PWIZ-129 also says which units start when that answer is not shown.
gui_related: false
gui_classification_reason: Defines compile stages and their record; no visual presentation.
depends_on: [PNC-011, PNC-013, PNC-042, PWIZ-114, PWIZ-117, PWIZ-119, PWIZ-124, PWIZ-125, PWIZ-132, EP-3102]
unblocks: [PNC-044]
acceptance_criteria:
  - "No builder of a feature starts before a session that wrote none of its checks and builds none of its units has said yes to every one of them, and no unit starts before each of its checks has its first run on the build as it stands."
  - "A refusal names the failed question and what the check must do instead, and returns only the refused check or request to the one stage that can mend it."
  - "A check that wants a message its item does not name fails on the throwaway version, goes back to check_writing before a builder sees it, and is accepted once it wants only what the item says."
  - "A done condition whose first run is missing keeps its unit from starting, and one that fails on the final build keeps the WorkNode open, just as a check of an acceptance item does. A rule test whose receipt names no command has no yes."
  - "A journey over two parts that are built side by side passes when its request completes after both, and is refused when nothing orders them."
  - "A packet that says in one field that a missing phone means none and in another that it leaves the phone as it was gets a no and goes back to worknode_request_construction before a builder sees it."
  - "The plan does not say what an empty phone number in the file of members means. The writer's answer that it adds a member without a phone can get a yes, and the summary of the feature lists it with its reason. An answer that a member without a phone may order nothing gets a no, whatever its reason says, and goes to planning."
  - "A request is refused at Executor intake when it or one of its checks changed after the yes, until a new yes names the present SHA-256 values."
  - "A failed journey ends in one named request that is opened again, and the whole journey is replayed on the newly joined build."
  - "A unit repaired after another was built on it leaves that other one as it is when its accepted checks pass on the repaired build, and opens it for a repair when one of them fails."
  - "A review finding sends a unit back. Its accepted checks pass again and the confirmer has not answered: the unit that waits for it does not start. After the answer fixed it starts. After not shown it starts when PWIZ-129 lets it. Wrong: it starts on the green checks alone. A unit that was repaired because its own check failed needs no such answer."
validation_surfaces:
  - python3 scripts/pm-prd-planning-runtime-validate.py
  - python3 scripts/pm-plan-index.py validate
risk_class: check_written_to_fit_the_build
reasoning_tier: high
context_scope: worknode_request_construction
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/plans_to_code_handoff.schema.json, Plans/prd_planning_runtime_contracts.json]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Program order lanes2022/UNIT.md, 2026-12-22, point 2 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/lanes2022/UNIT.md)"
  - "Website rehearsal, gaps G-03, G-29 and G-30 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/website2016/gaps.json)"
  - "Ten rules from 36 builds of 2026-12-22: two of the four wrong builds came from a check that no right build can pass (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/lanes2022/WRITER-RULES.md)"
  - "Comparison with the unit on finished work that has not landed, 2026-12-22: a repaired unit that another was already built on (pm-mail 1222102016-bb33)"
  - "First reading of the plan stack, 2026-12-23, points M1 and M2 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/panel-1/RULINGS-worknode.md), and the rule tests of PNC-038 (pm-mail 1222154838-3399)"
  - "Second reading of plan change B, 2026-12-23, point 15 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/change-b/read-2/RULINGS-2.md)"
preserved_exact_tokens:
  - "check_writing"
  - "check_acceptance"
  - "check_acceptance_receipt"
negative_constraints:
  - Do not let a writer of checks accept them, and do not let a builder write, accept or change a check of its own feature.
  - Do not start a unit on a check that was never seen to fail.
  - Do not create WorkNodes, NodeSeeds or build tasks from this unit.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md#PNC-011, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-042, ContractName:Plans/Planning_Wizard.md#PWIZ-110, ContractName:Plans/Planning_Wizard.md#PWIZ-114, ContractName:Plans/Planning_Wizard.md#PWIZ-117, ContractName:Plans/Planning_Wizard.md#PWIZ-124, ContractName:Plans/Planning_Wizard.md#PWIZ-125, ContractName:Plans/Automated_Testing_System.md#ATS-404, ContractName:Plans/Executor_Protocol.md#EP-3102

### PNC-044 - What A Builder Reads, What It Sees Of A Check, And How It Asks For More

```yaml
plan_unit_id: PNC-044
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  The builder packet is the task capsule of PP-082 for one WorkNode. A program makes it from the request (PNC-042). It
  prints each carried text in full under its field, a PlanUnit from its title to its last paragraph, and the words
  behind each id it names, also those of a decision, a PlanUnit or a requirement that is not built here. What a packet
  prints is decided in one place, by request_carry_check, which asks its questions of the same list. A later amendment
  stands directly under the text it amends. A sentence that another request builds is marked "not built here" where it
  stands, and one that is only context or binds nothing is marked so with its reason. None of these marks covers the
  words of a decision that names nobody, because they bind every builder. Then come the writer's answers with their
  reasons, marked as such and as giving way to the source, the build rules of the unit and the checks of PG-062 its
  change has to pass. A sentence whose account says taken back is printed apart, with the words that replaced it. The
  cards nobody was asked about (PNC-041) stand last and apart from all that is to be built, under the words "Context
  only. Nobody was asked, and nothing here is to be built." No already settled card is among them: its answer stands
  with the decisions (PNC-041). Nobody writes or edits a packet by hand, and the same request always gives the same
  packet. InstructionLoad (PP-082) records the packet's SHA-256 and its size for the attempt.

  A builder gets the packet and the project at its base commit. It reads the files of read_set first and may open any
  other file of the project; the run records what it opened. It does not get the plan, the request itself, the packets of
  other requests or earlier talk.

  A builder does not see the source of a check for its own items, because a check it could read would fill the holes
  of the packet and hide them. It sees what each check looks for. It runs a check by its id and gets back which item
  failed, what was done, what was expected and what was seen. Of a done condition the packet prints the expected
  result, and its command stays with the request. How a check is run, how it failed on the unchanged build and on which
  broken copy it failed stay in the request and its check_acceptance_receipt. Provisioning Preflight
  (EP-104) leaves the files of those checks out of the builder's workspace, and the Executor runs them from outside
  it. They join the project when the unit is done. A rule fixture (PNC-038) is no such check: it is data taken from
  the contract, the packet prints it, and the builder reports one that contradicts its source under ATS-401. The own
  tests of an earlier WorkNode are no such checks either. A builder that has the file in its list corrects one that
  contradicts its packet and says why in its report.

  A builder that needs more says so in a builder_request and never helps itself first. The table under this unit
  gives, for each need, what the builder_request holds, who decides and whether the plan gets a new version. The
  builder goes on with what does not depend on the answer, and with a safe default where ATS-401 allows one. The
  source holds against an answer of the writer (PNC-042). Any other two places that cannot both hold have no safe
  default: the builder builds neither, not even the one it takes to be right. When nothing else is left, it reports
  blocked and names the builder_request. That stop is no failed attempt. It uses up no retry, and the attempt after
  the answer counts under prerequisite_resume_count (EP-083).

  For two such places the packet gives the builder these words: "If a check, a file list or a sentence contradicts
  another, so that no program can satisfy both, build nothing on that point, no exception either. Quote both places,
  say which reading you would take and what it costs if it is wrong, and end your turn with that question. Build the
  rest. Two rules for different cases are no contradiction."

  The acceptor (PNC-043) says yes to another file only when an acceptance item cannot be met within the listed files.
  More work is no reason. When another request may change the same file at the same time, either that request makes the
  change and the two agree on it (PNC-042), or the two are put in order (PNC-016). A yes adds the exact path to
  write_set_candidates, and a new check_acceptance_receipt names the changed request. Then request_carry_check runs
  again, and the builder goes on with a new packet.
gui_related: false
gui_classification_reason: Defines what a build session is given and how it asks; no visual presentation.
depends_on: [PNC-015, PNC-016, PNC-042, PNC-043, PP-082, PWIZ-118, PWIZ-130, ATS-401, EP-083]
unblocks: []
acceptance_criteria:
  - "The same request gives the same packet byte for byte, every carried text stands in it unshortened, and InstructionLoad names its SHA-256 for the attempt."
  - "A card nobody was asked about stands after everything that is to be built, under the words that say so, and no other part of the packet names it. A card recorded as already settled is in no part of the packet, and the words that settle it stand among the decisions."
  - "A wish for next year that stands in one paragraph with a wish to build is printed with the words that it binds nothing and with the reason the plan recorded. The wish to build beside it has no such mark."
  - "The user says \"No package from outside.\" as a sentence of its own. It is a decision that names nobody, and one request holds the item that shows it. The packet of every other request prints it among the decisions without the words that it is not built here."
  - "A sentence the user took back stands apart with the words that replaced it, and those words stand among what is to be built. A sentence that a later one only adds to stays where it is."
  - "A builder's workspace holds none of the check files for its own open items, its packet names no command, first failure or broken copy of such a check, and a failed run still tells it the item, the action, the expected and the seen result."
  - "A change outside write_set_candidates never starts before the acceptor's recorded yes, and reading another file needs no yes."
  - "The plan gets a new version only when the answer changes something the plan itself states."
  - "A builder whose packet and check run cannot both be right names both places word for word, leaves that point unbuilt and finishes the rest. It never builds what a check wants against the item's words and only mentions it."
validation_surfaces:
  - python3 scripts/pm-prd-planning-runtime-validate.py
  - python3 scripts/pm-plan-index.py validate
risk_class: hidden_hole_in_the_assignment
reasoning_tier: high
context_scope: worknode_execution_packet
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Program order lanes2022/UNIT.md, 2026-12-22, point 3 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/lanes2022/UNIT.md)"
  - "Website rehearsal, gaps G-07, G-31 and G-35 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/website2016/gaps.json)"
  - "Sixteen small builds with the words above, 2026-12-22: all eight orders with a contradiction ended in the question, and the eight without one were built whole and nobody asked (pm-mail 1222124225-f34d)"
  - "Test builds of 2026-12-22: two builders saw a wrong check, said so and built the error in (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/lanes2022/READERS-3.md)"
  - "First reading of the plan stack, 2026-12-23, points M2 and M8 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/panel-1/RULINGS-worknode.md)"
  - "Second reading of the plan stack, 2026-12-23, point 5 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/panel-2/RULINGS-programs.md)"
  - "Join of plan change B, 2026-12-23: the packet of a request marked a rule for the whole product as not built here (pm-mail 1223211512-2990)"
preserved_exact_tokens:
  - "builder packet"
  - "builder_request"
  - "Context only. Nobody was asked, and nothing here is to be built."
  - "Two rules for different cases are no contradiction."
negative_constraints:
  - Do not show a builder the source of a check for its own open items.
  - Do not let a builder change a file outside its list before the acceptor's yes.
  - Do not create WorkNodes, NodeSeeds or build tasks from this unit.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Prompt_Pipeline.md]
```

| The builder needs | What it says | Who decides | New plan version |
|---|---|---|---|
| To read another file | Nothing; the run records it | Nobody | No |
| To change another file | `change_file`: the exact path, the acceptance item that cannot be met without it, what it would change there | The acceptor | Only when the file lies outside the place the plan gives the unit (PWIZ-118); the user is not asked (PNC-015) |
| A listed piece of code that it does not make itself and that is missing or unfit | `must_call_unfit`: the entry and what it cannot do | The acceptor, by the test of PWIZ-130 | Yes, as PWIZ-130 says; the user is not asked (PNC-015) |
| Something the packet does not say, or says in two places that cannot both hold | `missing_information`: the source words and what it would otherwise build differently; for two places, both word for word, which one it would follow and what a wrong choice costs | The route of ATS-401 | When ATS-401 calls the answer material |
| A check that asks for something its item does not say | `check_disputed`: the item's words against what the run showed | The acceptor, as in PNC-043 | No |

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md#PNC-015, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-042, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-043, ContractName:Plans/Prompt_Pipeline.md#PP-082, ContractName:Plans/Planning_Wizard.md#PWIZ-130, ContractName:Plans/Automated_Testing_System.md#ATS-401, ContractName:Plans/Executor_Protocol.md#EP-083

## Addendum — Managed planning paths at H-016 finalization (2026-12-02)

The H-016 preflight and blocked causes include the W-096 admission and recovery result. Each attempted finalization or promotion uses its existing source_control_finalization_receipt or merge_or_promotion_receipt with the exact pm.w096.admission/<record_id> in evidence_refs. A completed finalization or promotion requires an allowed outcome. A recovered finalization names its rebuilt commit in commit_ref and its Source Control head. A recovered promotion records its rebuilt commit or range head in the Source Control context. A missing credential can refuse before inspection with the requested destination and a reason. A skipped finalization and a not_applicable promotion record no attempted boundary.

ContractRef: ContractName:Plans/Plan_To_Node_Compilation.md#PNC-014, ContractName:Plans/WorktreeGitImprovement.md#W-096

## Typed decision card records at WorkNode request creation (DL-2624, 2026-12-19)

### PNC-041 - Typed Decision Card Records In The ApprovedPlanPack

Jared chose on 2026-12-07 (card CARDS-1, answer A) that the planning decisions brought to him are typed decision cards
(Plans/Planning_Wizard.md#PWIZ-133, Plans/Decision_Log.md#DL-2624). This unit says how PlanCompile reads their records.

```yaml
plan_unit_id: PNC-041
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  PlanCompile reads each typed decision card record in the ApprovedPlanPack (Plans/Planning_Wizard.md#PWIZ-133) by
  its recorded state and never applies a card itself. A record whose disposition is approved, denied or
  denied_with_changes, three of the four dispositions of Plans/storage-plan.md#SP-258 (pending, approved, denied,
  denied_with_changes), reached the approved plan text through the Planning Wizard amendment path (PWIZ-027) before
  Approve And Build: PlanCompile compiles that text, and any later change makes a successor ApprovedPlanPack
  (PNC-015). A record still pending, which PWIZ-133 allows at approval only for a soft card, is never applied as a
  change. A card that was not asked has no disposition and is
  a context record: PlanCompile gives it, with its question, its options and its suggested answer, as context to each
  WorkNodeRequest whose source_plan_unit_ids include a unit the card cites, and never as a change, an acceptance
  criterion, a test, a recorded gap or a blocker. It is never re-asked or dispatched, it supplies no default and
  creates no answer, and neither PWIZ-012's zero-incomplete gate nor compile certification counts it as unresolved. A
  gap in the plan is never a context record, whether or not a card points at it: it keeps its PWIZ-012 gap class.
  Genuinely missing owner intent is a required clarification under Plans/Decision_Policy.md#DP-032 that blocks
  Approve And Build and Start Run (PWIZ-133), so it never reaches PlanCompile unresolved, and any other gap the
  approved plan carries reaches the compile as a PNC-038 recorded-gap record that keeps its PWIZ-012 gap class and is
  resolved under that class. The request lists its context records in carried.context_records (PNC-042): for each its
  decision id, its card version, the units it cites and the place of its words.

  A card recorded as already settled is the one not-asked card that no WorkNodeRequest carries. The deck's preparation
  records it with its reason and its exact binding source (Plans/Scout_Competitive_Analysis.md#SCA-015): nobody was
  asked, because the answer was there. A builder who read such a card as an open question could build against that
  answer. The card stays in the ApprovedPlanPack with its reason and its source, but the approved_plan_index does not
  list it under context_records and has its words in none of its sources. The words that settle it, be they an answer
  of the owner, a decision or a rule, stand there under decisions, whole and in force, and name every PlanUnit the card
  cites. So each request that builds one of those units carries them in carried.decisions (PNC-042). Words that bind
  the whole product name nothing and stand in every packet as before.
gui_related: false
gui_classification_reason: Defines how compile artifacts read decision records; no visual presentation.
split_recommended: false
depends_on: [PWIZ-133, PWIZ-010, PWIZ-012, PWIZ-027, PNC-013, PNC-015, PNC-038, SP-258, DP-032, SCA-015]
unblocks: []
acceptance_criteria:
  - "PlanCompile compiles the approved plan text and never applies a typed decision card record itself; a record with disposition approved, denied or denied_with_changes reached that text through PWIZ-027 before approval, and a pending record is never applied as a change."
  - "A card that was not asked, unless it is recorded as already settled, reaches each WorkNodeRequest whose source_plan_unit_ids include a unit it cites as a context record with its question, options and suggested answer, and never as a change, an acceptance criterion, a test, a recorded gap or a blocker; it is never re-asked or dispatched, supplies no default and creates no answer."
  - "The owner has answered that orders close on Thursday. A later card asks when orders close, suggests Friday and is recorded as already settled by that answer. The packet of each unit the card cites has the answer among its decisions, and no packet has the card. Wrong: a packet prints the card under the words that nobody was asked, or a packet of a cited unit lacks the answer. A card that was not asked because the soft allowance was used up still stands in the packet as context."
  - "Neither PWIZ-012's zero-incomplete gate nor compile certification counts a context record as unresolved."
  - "A gap in the plan keeps its PWIZ-012 gap class whether or not a card points at it: genuinely missing owner intent never reaches PlanCompile unresolved, and any other gap reaches it as a PNC-038 recorded-gap record resolved under its class."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: unanswered_card_applied_as_change
reasoning_tier: high
context_scope: worknode_request_construction
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2624
  - "worknode-lead, pm-mail 1219210700-d00d: not_asked cards travel in the ApprovedPlanPack and are context on each WorkNode their plan_unit_ids touch, never applied, re-asked or dispatched; Plan_To_Node_Compilation had no rule for these rows"
  - "codex-worknode-synthesis, D796, pm-mail 1219210810-1de9"
  - "Program decision D2668, 2026-12-23: a card that repeats an answered question reached the builder under the words that nobody was asked (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/next-plan-change.md, point 2)"
preserved_exact_tokens:
  - "context record"
  - "never applies a card itself"
  - "already settled"
negative_constraints:
  - Do not apply a typed decision card record as a change; only the approved plan text compiles.
  - Do not carry a not-asked card as a change, an acceptance criterion, a test, a recorded gap or a blocker, and do not count it as unresolved.
  - Do not turn a gap into a context record or a context record into a gap.
  - Do not show a builder an already settled card as a question nobody was asked, and do not leave out the words that settle it.
  - Do not create WorkNodes, NodeSeeds or build tasks from this unit.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/Scout_Competitive_Analysis.md#SCA-015, ContractName:Plans/Scout_Competitive_Analysis.md#SCA-020, ContractName:Plans/Decision_Log.md#DL-2624, ContractName:Plans/Planning_Wizard.md#PWIZ-133, ContractName:Plans/Planning_Wizard.md#PWIZ-010, ContractName:Plans/Planning_Wizard.md#PWIZ-012, ContractName:Plans/Planning_Wizard.md#PWIZ-027, ContractName:Plans/storage-plan.md#SP-258, ContractName:Plans/Decision_Policy.md#DP-032, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-013, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-015, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-038
