# Shard 021: PlanUnits

Source: `Plans/Run_Modes.md`

Source lines: L737-L1595

Source SHA256: `8322a9423758df5b6c58cf5374df0be6d466be9801bf883a893e2e75d642563b`

---

## PlanUnits

### RM-002 - Run Modes Document Identity And Compliance

```yaml
{plan_unit_id: "RM-002", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Run_Modes.md is the canonical Run Modes SSOT and owner-section document; it preserves Puppet Master naming, deterministic defaults, no-open-question posture, and cross-reference compliance with DRY, contracts, glossary, and decision-policy owners.", gui_related: true, gui_classification_reason: "This unit preserves user-visible GUI, UI, surface, workflow, or visual presentation requirements.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "CV-002"], unblocks: [], acceptance_criteria: ["RM-002 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "owner_identity_drift", reasoning_tier: "standard", context_scope: "run_modes_identity", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "run_modes_document_identity", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0001", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0002", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0003"], preserved_exact_tokens: ["Run Modes (Canonical SSOT)", "Canonical owner-section requirements", "Identity and blocked-policy transfer cluster", "Puppet Master", "No open questions", "deterministic defaults"], negative_constraints: [], preserved_contractrefs: [], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/DRY_Rules.md", "Plans/Decision_Policy.md", "Plans/Contracts_V0.md"]}
```

### RM-003 - Run Modes SSOT And DRY Boundary

The SSOT references (DRY) rule uses `Plans/Run_Modes.md#MODE-ask` as the example reference to the canonical Ask mode definition.

```yaml
{plan_unit_id: "RM-003", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Run_Modes.md is the single canonical source of truth for run-mode definitions, strategy selection, budgets, and kill conditions; other docs must reference its anchors rather than restating those contracts.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "BPM-004"], unblocks: [], acceptance_criteria: ["RM-003 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "drY_boundary_drift", reasoning_tier: "standard", context_scope: "run_modes_ssot", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "run_modes_ssot_boundary", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0004", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0005"], preserved_exact_tokens: ["single canonical source of truth", "Plans/Run_Modes.md#MODE-ask", "SSOT references (DRY)", "ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md"], negative_constraints: ["Other plan documents MUST reference Run_Modes.md by anchor rather than restating mode definitions, strategy selection rules, budgets, or kill conditions."], preserved_contractrefs: ["ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md", "ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FileSafe.md, ContractName:Plans/Architecture_Invariants.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/DRY_Rules.md", "Plans/Glossary.md", "Plans/Decision_Policy.md"]}
```

### RM-004 - Runtime Mode And Overlay Enum Separation

```yaml
plan_unit_id: RM-004
unit_type: requirement
status: accepted
owner_doc: Plans/Run_Modes.md
canonical_text: Runtime modes stay ask|plan|regular|yolo and overlays none|plan|deep_plan|debug|interview|brainstorm|crew.
  YOLO is runtime yolo, distinct from the Full permission profile. Overlay availability admits app Goal/Crew/Plan/Deep
  Plan and scheduled work under RM-053; overlays, defaults, schedules and messages never widen parent/receiver
  execution authority.
gui_related: false
gui_classification_reason: This unit preserves backend, runtime, policy, storage, provider, or ownership requirements
  rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- ACD-006
- UCC-001
- RM-053
unblocks: []
acceptance_criteria:
- RM-004 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "Runtime mode stays one of ask, plan, regular or yolo, and overlay stays one of none, plan, deep_plan, debug, interview, brainstorm or crew."
- "YOLO is the runtime mode yolo and is not the Full permission profile, so the two settings are not interchangeable."
- "An overlay, default, schedule or message never widens parent or receiver execution authority."
- "A child run inherits the parent runtime ceiling and may narrow it only."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: runtime_enum_drift
reasoning_tier: standard
context_scope: run_mode_definition
implementation_surfaces:
- Plans/Run_Modes.md
node_compile_hint:
  mode: runtime_mode_overlay_enum_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0006
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0007
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Q11/N21/N22 reversals/Y1
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "Plan mode and scheduled
  tasks are also available in no project. It''s only planning wizard/prd builder/orchestrator that isn''t."'
preserved_exact_tokens:
- ask|plan|regular|yolo
- none|plan|deep_plan|debug|interview|brainstorm|crew
- debug
- deep_plan
- interview
- brainstorm
- crew
negative_constraints:
- overlay choice must not widen runtime authority.
- children inherit the parent runtime ceiling and may narrow it only.
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Commands_System.md, ContractName:Plans/orchestrator-subagent-integration.md'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Run_Modes.md
- Plans/assistant-chat-design.md
- Plans/Commands_System.md
- Plans/orchestrator-subagent-integration.md
```

### RM-005 - GUI Workflow Affordance Boundary

```yaml
{plan_unit_id: "RM-005", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "External IDE assistant-mode baselines may validate visible progress and review/apply affordances, but PM maps those affordances to /agent, /apply, operation-card/terminal surfaces, and the runtime authority enum instead of treating external products as owners.", gui_related: true, gui_classification_reason: "This unit preserves user-visible GUI, UI, surface, workflow, or visual presentation requirements.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "ACD-008", "UCC-001"], unblocks: [], acceptance_criteria: ["RM-005 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "external_baseline_owner_drift", reasoning_tier: "standard", context_scope: "run_mode_gui_boundary", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "workflow_affordance_owner_boundary", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0007"], preserved_exact_tokens: ["JetBrains chat/agent modes", "Junie", "visible progress", "review/apply affordances", "/agent", "/apply", "operation-card/terminal surfaces", "runtime authority enum"], negative_constraints: ["External IDE baselines validate comparable affordances but do not become Puppet Master owner docs."], preserved_contractrefs: ["ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Commands_System.md, ContractName:Plans/orchestrator-subagent-integration.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/assistant-chat-design.md", "Plans/UI_Command_Catalog.md"]}
```

### RM-006 - Read-Only Ask And Plan Modes

```yaml
{plan_unit_id: "RM-006", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "ask and plan are read-only postures: ask is inspection/explanation only, plan is planning only, and plan may carry plan or deep_plan overlay identity without granting project mutation authority.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "ACD-006", "SP-001", "F2-086"], unblocks: [], acceptance_criteria: ["RM-006 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "An ask run stays read-only for inspection and explanation, so it carries no project mutation authority.", "A plan run stays read-only for planning and carries no execution authority.", "A plan run may carry plan or deep_plan overlay identity and still hold no project mutation authority."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "read_only_mode_widening", reasoning_tier: "standard", context_scope: "run_mode_definition", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "ask_plan_read_only_modes", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0008", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0009"], preserved_exact_tokens: ["ask", "plan", "read-only inspection and explanation posture", "read-only planning posture", "plan_output_scaffold_v1"], negative_constraints: ["No project mutation or execution authority is implied by ask or plan."], preserved_contractrefs: ["ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/FileSafe.md, ContractName:Plans/Prompt_Pipeline.md", "ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/storage-plan.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/FileSafe.md", "Plans/Prompt_Pipeline.md", "Plans/storage-plan.md"]}
```

### RM-007 - Execution-Capable Regular And Yolo Modes

```yaml
plan_unit_id: RM-007
unit_type: requirement
status: accepted
owner_doc: Plans/Run_Modes.md
canonical_text: regular retains ordinary approvals; yolo is task-scoped full automation including ordinary
  git push/publication/needed repository creation without repeated human yes, composed through PS-146/148.
  No pauses keeps FileSafe active. Amended 2026-12-01 (DL-2612). For a run using No guards, FileSafe allows all commands without asking or blocking, including destructive commands, access to sensitive files and writes outside the task’s write roots. Pre-write safe points for undo, receipts and logs stay on. Both YOLO choices use the same mandatory DAE strategy. Provider constraints, protected-human decisions and Y1 remain. Exact human-approved Project
  build grants supply the hands-off Orchestrator authority in PS-147, never a synonym for Full or unconstrained
  session approval.
gui_related: false
gui_classification_reason: This unit preserves backend, runtime, policy, storage, provider, or ownership requirements
  rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- PS-001
- F2-086
- CBP-003
- RM-053
- PS-146
- PS-147
- PS-148
unblocks: []
acceptance_criteria:
- RM-007 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "For an otherwise admitted task-scoped No pauses push, publication or needed repository create, mode authority covers the ordinary effect without another human approval once its exact target and retained checks pass."
- "Hands-off Orchestrator build authority comes from the exact human-approved Project build grant. Selecting Full or granting an ordinary session approval does not supply that grant."
- "In Regular, an ordinary ask pauses for an available interactive approval path. With no presenter and no supported pending HITL at the current boundary, it records headless_ask_denied and does not dispatch."
- "A No guards run still takes mandatory DAE and records the pre-write safe points, receipts and logs. Provider constraints, protected-human decisions and Y1 still apply."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: execution_mode_authority_drift
reasoning_tier: standard
context_scope: run_mode_definition
implementation_surfaces:
- Plans/Run_Modes.md
node_compile_hint:
  mode: regular_yolo_execution_modes
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0010
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0011
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- regular
- yolo
- standard execution posture with normal approvals
- full-automation execution posture
negative_constraints:
- Both YOLO choices respect child capability narrowing and provider restrictions. No pauses retains FileSafe guardrails.
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Prompt_Pipeline.md'
- 'ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/FileSafe.md, ContractName:Plans/Prompt_Pipeline.md'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Run_Modes.md
- Plans/Permissions_System.md
- Plans/FileSafe.md
- Plans/Prompt_Pipeline.md
```

### RM-008 - HTE Hosted Tool Execution Strategy

```yaml
{plan_unit_id: "RM-008", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Hosted Tool Execution keeps provider CLIs in plan/reasoner and no-side-effect posture while Puppet Master owns every real action through its tools, permissions, FileSafe stack, and hosted action loop; provider tool_use in HTE is a kill condition.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "CBP-003", "CBP-005", "T-001", "PS-001", "F2-086"], unblocks: [], acceptance_criteria: ["RM-008 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "During HTE the provider CLI stays in plan/reasoner and no-side-effect posture, and every real action goes through PM tools, permissions and FileSafe stack.", "A provider tool_use observed in the stream during HTE is a kill condition, recorded as kill.hte_tool_observed.", "HTE does not allow delegated tool execution, so no provider call in that posture performs the action itself."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "delegated_tool_leakage", reasoning_tier: "standard", context_scope: "execution_strategy", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "hte_execution_strategy", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0012", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0013"], preserved_exact_tokens: ["STRATEGY-HTE", "HTE — Hosted Tool Execution", "plan/reasoner only", "no-tools / no-side-effect", "/plan/regular", "kill.hte_tool_observed"], negative_constraints: ["HTE MUST NOT allow delegated tool execution.", "Any tool-call observation from the provider stream during HTE is a kill condition."], preserved_contractrefs: ["ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Architecture_Invariants.md#INV-009"], compatibility_only_notes: ["The legacy /plan/regular shorthand maps to ask/plan/regular default HTE unless regular explicitly selects DAE and provider policy allows it."], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/CLI_Bridged_Providers.md", "Plans/Tools.md", "Plans/FileSafe.md"]}
```

### RM-009 - DAE Jail And Worktree Strategy

```yaml
plan_unit_id: RM-009
unit_type: requirement
status: accepted
owner_doc: Plans/Run_Modes.md
canonical_text: DAE executes only inside an admitted isolated PM-managed jail, worktree or equivalent application-root
  workspace, with exact scope/Computer/Host/Environment/working_directory identity. Canonical target roots
  are not directly writable. Real jail diff and verified remote results are authoritative; provider reports
  alone are correlation. App context does not invent a worktree/Project, disable dae_allowed, skip scans/FileSafe
  or permit direct-host fallback. Mutations reconcile only after the same gates.
gui_related: false
gui_classification_reason: This unit preserves backend, runtime, policy, storage, provider, or ownership requirements
  rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- CBP-003
- CBP-005
- T-001
- PS-001
- F2-086
- RM-053
- F2-213
unblocks: []
acceptance_criteria:
- RM-009 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "DAE executes only inside an admitted isolated PM-managed jail, worktree or equivalent application-root workspace, so no DAE attempt runs against the canonical target roots directly."
- "The canonical workspace is not directly writable during DAE, so a write outside the admitted jail does not land in it."
- "A provider that cannot offer deterministic pre-spawn restriction or tool-policy injection advertises dae_allowed = false and is not selected for DAE."
- "Mutations from the DAE jail reconcile into the target only after the same scans and FileSafe gates pass, and the actual jail diff rather than a provider report is what reconciles."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: dae_isolation_drift
reasoning_tier: standard
context_scope: execution_strategy
implementation_surfaces:
- Plans/Run_Modes.md
node_compile_hint:
  mode: dae_jail_worktree_strategy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0014
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0015
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N6/Q11/N21 reversal
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "Plan mode and scheduled
  tasks are also available in no project. It''s only planning wizard/prd builder/orchestrator that isn''t."'
preserved_exact_tokens:
- STRATEGY-DAE
- DAE — Delegated Agent Execution
- 2.2.1 DAE worktree context
- working_directory
- worktree_id
- worktree_branch
- is_worktree
- dae_allowed = false
- actual jail diff
negative_constraints:
- The canonical workspace MUST NOT be directly writable during DAE.
- Providers that cannot offer deterministic pre-spawn restriction / tool-policy injection MUST advertise dae_allowed
  = false and cannot be selected for DAE.
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/assistant-chat-design.md'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Run_Modes.md
- Plans/Executor_Protocol.md
- Plans/assistant-chat-design.md
- Plans/CLI_Bridged_Providers.md
- Plans/FileSafe.md
```

### RM-010 - Surface State Runtime Normalization Table

```yaml
{plan_unit_id: "RM-010", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Surface states normalize to runtime mode before strategy selection: Ask to ask, Plan and Deep Plan to plan, Agent/Debug/Interview/BrainStorm/Crew standard approvals to regular, and explicit YOLO posture outside Interview to yolo. An interview always normalizes to regular before strategy selection, including with a remembered yolo preference.", gui_related: true, gui_classification_reason: "This unit preserves user-visible GUI, UI, surface, workflow, or visual presentation requirements.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "ACD-008", "ACD-006", "CV-002", "CV-006", "UCC-001"], unblocks: [], acceptance_criteria: ["RM-010 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "Before strategy selection, standard Debug resolves to regular and explicit YOLO Debug resolves to yolo.", "Plan and Deep Plan normalize to plan with writes_allowed false for task-file changes. An admitted update to the Plan’s own To-Do or ledger record can use the owner command without changing that mode.", "Interview, BrainStorm and Crew execute surfaces with standard approvals normalize to `regular` and add no runtime-mode enum value of their own.", "Ask normalizes to ask before strategy selection. Deep Plan keeps its deep_plan overlay even though its normalized runtime mode is plan.", "An Interview started with a remembered yolo preference normalizes to regular before strategy selection."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "surface_runtime_mapping_drift", reasoning_tier: "standard", context_scope: "strategy_selection_gui_normalization", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "surface_state_runtime_normalization", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0016"], preserved_exact_tokens: ["Ask", "Plan", "Deep Plan", "Agent", "Debug", "Interview", "BrainStorm", "Crew", "Explicit YOLO posture outside Debug", "Normalized runtime mode"], negative_constraints: ["Interview, BrainStorm, and Crew MUST NOT create additional runtime mode values."], preserved_contractrefs: ["ContractRef: PolicyRule:Decision_Policy.md§2, PolicyRule:Decision_Policy.md§3", "ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Contracts_V0.md", "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Run_Modes.md, ContractName:Plans/Tools.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/assistant-chat-design.md", "Plans/Prompt_Pipeline.md", "Plans/Contracts_V0.md"]}
```

### RM-011 - Deterministic Strategy Selection Algorithm

```yaml
plan_unit_id: RM-011
unit_type: requirement
status: accepted
owner_doc: Plans/Run_Modes.md
canonical_text: 'Strategy remains the deterministic function of requested mode, overlay, config and policy:
  ask/plan always HTE, regular HTE unless explicitly requested allowed DAE, yolo always DAE. A provider with
  dae_allowed != true refuses before spawn with yolo_requires_dae_provider. App Goal/Crew/Plan builds/scheduled
  work and grant-covered Orchestrator work use the same rule; there is no HTE downgrade or desktop/raw-shell
  escape.'
gui_related: false
gui_classification_reason: This unit preserves backend, runtime, policy, storage, provider, or ownership requirements
  rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- CBP-003
- CBP-005
- T-001
- PS-001
- RM-053
unblocks: []
acceptance_criteria:
- RM-011 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "For an otherwise admissible Regular run, requesting dae through cli_bridged_strategy on a provider whose dae_allowed is not true yields HTE and strategy_resolution_reason regular_dae_disallowed."
- "A Regular run that starts with no explicit strategy request and no fallback records HTE and regular_hte_default."
- "When YOLO requires DAE and the chosen provider does not allow it, startup stops before provider spawn with yolo_requires_dae_provider and no run.started."
- "A run normalized to Ask or Plan always resolves to HTE. Repeating selection with identical mode, overlay, configuration and policy produces the same strategy."
- "For a legal start with explicit DAE in Regular and dae_allowed true, selection yields DAE. A YOLO start on an admitted DAE-capable provider also uses DAE."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: strategy_selection_drift
reasoning_tier: standard
context_scope: strategy_selection
implementation_surfaces:
- Plans/Run_Modes.md
node_compile_hint:
  mode: deterministic_strategy_selection
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0016
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N6/Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- Strategy selection is a pure function
- requested_runtime_mode
- effective_mode_overlay
- 'cli_bridged_strategy: "dae"'
- dae_allowed == true
- strategy_resolution_reason
negative_constraints:
- Given the same inputs, the same strategy MUST be selected.
- regular must not select DAE unless config requests it and provider policy allows it.
preserved_contractrefs:
- 'ContractRef: PolicyRule:Decision_Policy.md§2, PolicyRule:Decision_Policy.md§3'
- 'ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Contracts_V0.md'
- 'ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Run_Modes.md, ContractName:Plans/Tools.md'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Run_Modes.md
- Plans/CLI_Bridged_Providers.md
- Plans/Tools.md
- Plans/Decision_Policy.md
```

### RM-012 - Debug Overlay Runtime Resolution

```yaml
{plan_unit_id: "RM-012", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Debug is a workflow overlay plus target/evidence package, not a new runtime mode; automated Debug cannot execute in read-only mode, defaults to regular+HTE, treats yolo as explicit opt-in, and persists overlay, mode, strategy, reason, and active Debug Automation Profile snapshot in run.started.", gui_related: true, gui_classification_reason: "This unit preserves user-visible GUI, UI, surface, workflow, or visual presentation requirements.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "ACD-008", "ACD-006", "CV-002", "CV-006", "CBP-005", "UCC-001"], unblocks: [], acceptance_criteria: ["RM-012 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "Debug resolves as a workflow overlay plus a target and evidence package, so effective_mode_overlay = debug while the runtime mode stays one of the four modes.", "An automated Debug run cannot execute in read-only mode, so a Debug run with mode ask or plan is an invalid combination.", "Automated Debug defaults to regular mode with HTE, and yolo is only an explicit opt-in for it.", "run.started carries the overlay, mode, strategy, strategy_resolution_reason and the active Debug Automation Profile snapshot for the run."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "debug_mode_authority_drift", reasoning_tier: "standard", context_scope: "debug_runtime_overlay", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "debug_overlay_runtime_resolution", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0016"], preserved_exact_tokens: ["effective_mode_overlay = debug", "Debug Mode + regular + HTE", "Debug Mode + yolo", "run.started", "requested_mode_overlay", "strategy_resolution_reason", "Debug Automation Profile snapshot"], negative_constraints: ["Debug with mode ask or plan is an invalid automated-debug combination.", "Debug Mode + yolo is an advanced opt-in only and MUST NOT become the default Debug posture.", "yolo still requires DAE and MUST NOT silently downgrade to HTE."], preserved_contractrefs: ["ContractRef: PolicyRule:Decision_Policy.md§2, PolicyRule:Decision_Policy.md§3", "ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Contracts_V0.md", "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Run_Modes.md, ContractName:Plans/Tools.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/assistant-chat-design.md", "Plans/Contracts_V0.md", "Plans/CLI_Bridged_Providers.md"]}
```

### RM-013 - Runtime Governance Recovery Gap Register

```yaml
plan_unit_id: RM-013
unit_type: requirement
status: accepted
owner_doc: Plans/Run_Modes.md
canonical_text: P5 recovery remains lineage for the independently unresolved startup/backoff, Contribute(PR)-isolation,
  jail durability, Event recovery, attention, account-switch, blocked-semantics, gate-family and worktree-mode
  obligations. Each obligation is tracked as one dated, owner-routed blocker in the blocker register (`RMB-001`
  to `RMB-015`) of this document's FABLE Deferred Action Concrete Repair Addendum - 2026-07-08, whose `status`
  values are authoritative; no obligation is live mode behavior while its blocker is `open` or `owner_decision_required`,
  and a run that would depend on one is refused at admission with the blocker id as the reason. GATE-007 / GATE-008
  placement is resolved (`RMB-010`, reserved/tombstoned in Progression_Gates) and the unstable recovery UI labels
  are resolved (`RMB-013`). The former universal publication-approval/YOLO ambiguity is superseded by PS-146/147/148
  and RM-053 (`RMB-011`). That policy resolution is not evidence that providers, jails or remote interception
  already implement it.
gui_related: false
gui_classification_reason: This unit preserves backend, runtime, policy, storage, provider, or ownership requirements
  rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- PS-001
- SP-001
- CV-215
- RM-053
- PS-148
unblocks: []
acceptance_criteria:
- RM-013 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "While an obligation's blocker is open or owner_decision_required, that obligation is not live mode behaviour."
- "A run that would depend on such an obligation is refused at admission, and the refusal gives the blocker id as its reason."
- "Each unresolved obligation is tracked as one dated, owner-routed blocker in the blocker register, and the register's status values are the authoritative ones."
- "The policy resolution that superseded the publication-approval ambiguity is not treated as evidence that providers, jails or remote interception already implement it."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: governance_gap_loss
reasoning_tier: standard
context_scope: runtime_governance_gaps
implementation_surfaces:
- Plans/Run_Modes.md
node_compile_hint:
  mode: runtime_governance_recovery_gap_register
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0017
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- P5 run-mode governance recovery requirements
- startup recovery
- Contribute(PR) vs DAE isolation
- DAE-jail durability
- external_publish_side_effect
- /event recovery
- attention_required
- blocked semantics
- account-switch invalidation
- GATE-007 / GATE-008
negative_constraints: []
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md, ContractName:Plans/assistant-chat-design.md'
compatibility_only_notes: []
stale_retired_dispositions:
- Runtime-governance docs continue to sharpen rather than stabilize.
- '2026-11-03 Y1/O1–O3: current behavior is the replacement canonical_text; superseded source remains lineage
  only. Superseded clause: The P5 run-mode recovery section preserves implementation-blocking governance gaps
  around startup recovery, retry/backoff ownership, Contribute(PR) versus DAE isolation, DAE jail durability,
  external publish side effects, /event recovery, attention_required persistence, blocked semantics, account-switch
  invalidation, child-run account re-resolution, gate placement, and work-item posture.'
owner_hints:
- Plans/Run_Modes.md
- Plans/Decision_Policy.md
- Plans/Progression_Gates.md
- Plans/storage-plan.md
```

### RM-014 - Runtime Governance UI And Explanation Terminology

```yaml
{plan_unit_id: "RM-014", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Runtime recovery and explanation surfaces must converge on canonical allowed_action_ids[] and explanation-depth controls; unstable UI labels are warning examples, and ELI5/Expert changes simplify explanation depth without renaming canonical object names such as Feature Seam.", gui_related: true, gui_classification_reason: "This unit preserves user-visible GUI, UI, surface, workflow, or visual presentation requirements.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "UCC-001", "ACD-008", "CV-006"], unblocks: [], acceptance_criteria: ["RM-014 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "For one blocked episode, a GUI recovery surface offers that episode's canonical allowed_action_ids[], while a headless surface omits the GUI-only ones such as Open in Terminal.", "Switching between ELI5 and Expert changes explanation depth only, so canonical object names such as Feature Seam stay unchanged."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "ui_recovery_label_drift", reasoning_tier: "standard", context_scope: "runtime_governance_gui", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "runtime_governance_ui_explanation_terms", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0017"], preserved_exact_tokens: ["allowed_action_ids[]", "deny", "manual fix", "abort node", "ELI5/Expert", "Feature Seam"], negative_constraints: ["ELI5/Expert must simplify explanation depth, not canonical object names."], preserved_contractrefs: ["ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md, ContractName:Plans/assistant-chat-design.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/human-in-the-loop.md", "Plans/UI_Command_Catalog.md", "Plans/assistant-chat-design.md"]}
```

### RM-015 - Global Concurrency Cap Defaults

```yaml
{plan_unit_id: "RM-015", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Global run-strategy concurrency defaults are max_concurrent_crews_per_platform=4, max_concurrent_agents_per_crew=8, and max_total_active_agents=32; Persona or overlay configuration alone must not override them, and stale 5-crew/10-agent wording is retired.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "SP-001", "PS-001"], unblocks: [], acceptance_criteria: ["RM-015 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "The global run-strategy defaults are max_concurrent_crews_per_platform=4, max_concurrent_agents_per_crew=8 and max_total_active_agents=32.", "A Persona or overlay configuration on its own does not raise those three limits, so the limits in force stay the global ones.", "Work beyond a limit queues until a slot is free rather than being discarded or auto-widened.", "The stale 5-crews / 10-agents wording is retired and no longer describes the limits."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "budget_default_drift", reasoning_tier: "standard", context_scope: "runtime_budget_defaults", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "global_concurrency_cap_defaults", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0018", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0019"], preserved_exact_tokens: ["max_concurrent_crews_per_platform=4", "max_concurrent_agents_per_crew=8", "max_total_active_agents=32", "5-crews / 10-agents", "queue until a slot is free"], negative_constraints: ["Three-level concurrency limits apply globally across all run strategies and MUST NOT be overridden by Persona or overlay configuration alone.", "PM MUST NOT silently discard or auto-widen queued work."], preserved_contractrefs: ["ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/Executor_Protocol.md", "ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/interview-subagent-integration.md"], compatibility_only_notes: [], stale_retired_dispositions: ["Any 5-crews / 10-agents wording in downstream docs is stale drift and must be retired rather than treated as an alternate cap."], owner_hints: ["Plans/Run_Modes.md", "Plans/orchestrator-subagent-integration.md", "Plans/interview-subagent-integration.md", "Plans/Executor_Protocol.md"]}
```

### RM-016 - Run Envelope Budget Field Defaults

```yaml
{plan_unit_id: "RM-016", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Run supervisors enforce canonical run-envelope budget fields across strategies, freezing them into the envelope across pause/resume: max_nesting_depth=4, max_total_spawned_agents=99, max_tool_rounds=200, max_wall_ms=1200000, max_estimated_tokens=80000, max_same_shell_failure=3, max_write_thrashing=5 writes/10 min, max_retryable_errors=3, inherited task_timeout_ms, and warn_budget_pct=80.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "SP-001", "PS-001", "CBP-003"], unblocks: [], acceptance_criteria: ["RM-016 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "When no narrower override applies, the run envelope freezes max_nesting_depth=4, max_total_spawned_agents=99, max_tool_rounds=200, max_wall_ms=1200000 and max_estimated_tokens=80000.", "After a pause and resume, the envelope still carries the budget values it froze, so the resume does not recompute them.", "A task_timeout_ms may narrow the parent budget but does not exceed it.", "A budget override may narrow a default per run but does not widen past the hard policy ceiling."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "budget_field_drift", reasoning_tier: "standard", context_scope: "runtime_budget_defaults", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "run_envelope_budget_fields", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0020"], preserved_exact_tokens: ["max_nesting_depth", "max_total_spawned_agents", "max_tool_rounds", "max_wall_ms", "max_estimated_tokens", "max_same_shell_failure", "max_write_thrashing", "max_retryable_errors", "task_timeout_ms", "warn_budget_pct", "max_tokens", "max_wall_time"], negative_constraints: ["Budget overrides MAY narrow defaults per run, but MUST NOT widen beyond the hard policy ceiling.", "task_timeout_ms may narrow parent budget but MUST NOT exceed it."], preserved_contractrefs: ["ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Contracts_V0.md", "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/orchestrator-subagent-integration.md", "ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md"], compatibility_only_notes: ["Legacy A2A/OpenCode gap wording may call these ceilings max_tokens and max_wall_time; canonical keys are max_estimated_tokens and max_wall_ms."], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Executor_Protocol.md", "Plans/Contracts_V0.md", "Plans/CLI_Bridged_Providers.md", "Plans/storage-plan.md"]}
```

### RM-017 - Universal Kill And Terminal Reason Contract

```yaml
{plan_unit_id: "RM-017", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Run kill enforcement distinguishes pre-dispatch/supervisor kill.* triggers from terminal done.* outcomes, persists canonical stop reasons, retires consumer-facing kill.task_timeout, and keeps post-response budget overrun as done.budget_exceeded after usage is durably recorded.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "F2-086", "CBP-003", "PS-001", "CV-215", "SP-001"], unblocks: [], acceptance_criteria: ["RM-017 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "A pre-dispatch or supervisor stop uses a kill.* trigger, while a terminal run outcome uses done.*.", "A post-response budget overrun becomes done.budget_exceeded after its usage is durably recorded, not kill.budget_exceeded.", "kill.task_timeout is retired as the consumer-facing terminal alias, so a consumer reads the stop through the done.* outcome instead."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "stop_reason_drift", reasoning_tier: "standard", context_scope: "kill_conditions", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "universal_kill_terminal_reason_contract", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0021", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0022"], preserved_exact_tokens: ["KILL-CONDITIONS", "done.failed", "kill.*", "done.*", "done.task_timeout", "kill.budget_exceeded", "done.budget_exceeded", "kill.task_timeout"], negative_constraints: ["kill.budget_exceeded remains pre-dispatch only.", "Post-response budget-overrun cases MUST NOT be folded back into pre-dispatch kill.budget_exceeded.", "kill.task_timeout is retired as a consumer-facing terminal alias."], preserved_contractrefs: ["ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/CLI_Bridged_Providers.md", "ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/Contracts_V0.md", "ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Executor_Protocol.md", "ContractRef: ContractName:Plans/usage-feature.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md"], compatibility_only_notes: [], stale_retired_dispositions: ["kill.task_timeout is retired as a consumer-facing terminal alias."], owner_hints: ["Plans/Run_Modes.md", "Plans/FileSafe.md", "Plans/CLI_Bridged_Providers.md", "Plans/Executor_Protocol.md", "Plans/Contracts_V0.md", "Plans/usage-feature.md"]}
```

### RM-018 - Exact-Match Doom Loop Guard

```yaml
{plan_unit_id: "RM-018", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "The doom-loop guard compares only the same tool_name, serialized_args_hash, and error_message triple at the same nesting level across consecutive attempts; fuzzy, substring, or looks-similar matching is prohibited and broader retry suppression belongs to Tools.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "T-001", "CV-215"], unblocks: [], acceptance_criteria: ["RM-018 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "Within one run, two consecutive failing attempts at the same nesting level with identical tool_name, serialized_args_hash and error_message trigger immediate run termination by the exact-match guard.", "For an identical-failure stop, stop.identical_failure is a compatibility alias of kill.identical_failure and has no separate persisted event.", "A fuzzy match, a substring match or a looks similar heuristic does not produce the identical-failure stop.", "Consecutive failures at different nesting levels do not trigger this exact-match stop even when their tool, argument hash and error text are identical."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "retry_guard_overreach", reasoning_tier: "standard", context_scope: "kill_conditions", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "exact_match_doom_loop_guard", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0023"], preserved_exact_tokens: ["stop.identical_failure", "tool_name", "serialized_args_hash", "error_message", "same nesting level", "looks similar"], negative_constraints: ["Fuzzy matching, substring matching, and looks similar heuristics are prohibited for this terminal stop condition."], preserved_contractrefs: ["ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/Tools.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Executor_Protocol.md", "Plans/Architecture_Invariants.md", "Plans/Tools.md"]}
```

### RM-019 - Signal Handling Shutdown And Startup Recovery

```yaml
{plan_unit_id: "RM-019", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "PM entrypoints own shutdown signal fan-out, process group isolation, platform-specific teardown, idempotent shutdown, durability flushing, cancellation outcome mapping, and startup crash recovery that synthesizes done.crashed with crash_recovered metadata instead of silently dropping unfinished runs. Amended 2026-10-29 (D8/D9; PM7): Idle unload preserves live processes; restart reconciliation marks vanished work Lost/warning and tells each owning agent once, never silently kills or wakes a user-stopped thread.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "SP-001", "CV-215"], unblocks: [], acceptance_criteria: ["RM-019 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "A second shutdown signal during teardown does not run teardown twice, because shutdown is idempotent.", "Startup crash recovery synthesizes done.crashed with crash_recovered metadata for an unfinished run instead of dropping it.", "Restart reconciliation marks a vanished work item Lost with a warning and tells its owning agent once.", "Idle unload preserves live processes, and a user-stopped thread is not woken by reconciliation."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "runtime_lifecycle_drift", reasoning_tier: "standard", context_scope: "runtime_lifecycle", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "signal_shutdown_startup_recovery", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0024"], preserved_exact_tokens: ["signal.NotifyContext", "SIGTERM", "SIGINT", "SIGHUP", "setsid", "CREATE_NEW_PROCESS_GROUP", "CTRL_BREAK_EVENT", "done.cancelled", "done.crashed", "crash_recovered"], negative_constraints: ["PM MUST NOT silently drop an incomplete run or rewrite it as done.failed without the crash marker."], preserved_contractrefs: ["ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/LSPSupport.md, ContractName:Plans/Executor_Protocol.md", "ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/Contracts_V0.md", "ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Architecture_Invariants.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Executor_Protocol.md", "Plans/Contracts_V0.md", "Plans/storage-plan.md", "Plans/LSPSupport.md"]}
```

### RM-020 - Resource Disposal And Helper Health Monitoring

```yaml
{plan_unit_id: "RM-020", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Runtime teardown deterministically closes DB handles, MCP sessions, terminal shells, temporary files, and subprocess groups, emits diagnostics for failed teardown, mints new helper identity after restart, and monitors long-lived helper memory pressure for controlled restart or failover. Amended 2026-10-09 (DL-181): run teardown closes only the terminal shells the run owns that no terminal tab shows; a terminal shown as a tab, whether a human or an agent opened it, is never closed by run teardown: the agent's driving row, mark and writer lease go back to the human and the session keeps running (Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-182), and a bash process started with `detach: true` survives teardown (Plans/Tools.md#T-018). Amended 2026-10-29 (D8/D9; PM7): On resume reconcile pid/start-time/process-group identity, observable parent/children and stale feeds; a vanished child is Lost with one owner notice, not an invented clean completion.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "SP-001", "T-001", "CV-215", "DL-181"], unblocks: [], acceptance_criteria: ["RM-020 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "Runtime teardown closes DB handles, MCP sessions, temporary files and subprocess groups, and emits a diagnostic when one of those closes fails.", "Run teardown closes only the terminal shells the run owns that no terminal tab shows, and a terminal shown as a tab, whether a human or an agent opened it, is never closed by run teardown: the agent's driving row, mark and writer lease go back to the human and the session keeps running.", "A bash process started with `detach: true` survives teardown.", "After a restart the helper is minted with a new helper identity, and long-lived helper memory pressure is monitored for a controlled restart or failover.", "A child that vanishes while resume reconciles pid/start-time/process-group identity is Lost with one owner notice, not an invented clean completion."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "helper_lifecycle_drift", reasoning_tier: "standard", context_scope: "runtime_lifecycle", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "resource_disposal_helper_health_monitoring", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0025"], preserved_exact_tokens: ["Resource disposal and health monitoring", "DB handles", "MCP sessions", "terminal shells", "temporary files", "resident-set growth", "resource_pressure"], negative_constraints: ["PM MUST NOT silently reuse poisoned process state or abandoned shell/session state."], preserved_contractrefs: ["ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Tools.md, ContractName:Plans/orchestrator-subagent-integration.md", "ContractRef: ContractName:Plans/Architecture_Invariants.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Executor_Protocol.md"], compatibility_only_notes: [], stale_retired_dispositions: ["Amended 2026-10-09 (DL-181): run teardown never closes a terminal shown as a tab or a detached bash process; the agent's lease returns to the human."], owner_hints: ["Plans/Run_Modes.md", "Plans/storage-plan.md", "Plans/Tools.md", "Plans/orchestrator-subagent-integration.md", "Plans/Architecture_Invariants.md"]}
```

### RM-021 - HTE Tool Observation Kill Contract

```yaml
{plan_unit_id: "RM-021", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "The first provider-originated tool_use observed during HTE terminates the run immediately with stop_reason kill.hte_tool_observed in the terminal normalized done event and persisted run.completed metadata.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "CBP-003", "CBP-005", "T-001", "CV-215"], unblocks: [], acceptance_criteria: ["RM-021 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "The first provider-originated tool_use observed during HTE terminates the run immediately with stop_reason kill.hte_tool_observed.", "The terminal normalized done event and the persisted run.completed metadata both carry kill.hte_tool_observed as the stop reason."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "hte_kill_contract_drift", reasoning_tier: "standard", context_scope: "kill_conditions", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "hte_tool_observation_kill_contract", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0026"], preserved_exact_tokens: ["kill.hte_tool_observed", "tool_use", "terminal normalized done event", "run.completed"], negative_constraints: ["HTE MUST NOT allow delegated tool execution."], preserved_contractrefs: ["ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Architecture_Invariants.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Tools.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Executor_Protocol.md", "Plans/Architecture_Invariants.md", "Plans/Contracts_V0.md", "Plans/Tools.md"]}
```

### RM-022 - DAE Shell Failure And Write Thrash Counting

```yaml
{plan_unit_id: "RM-022", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "DAE-specific kill counting treats shell_failure as actual executed canonical shell invocation failures for one normalized fingerprint, excludes denials and UI-only terminal actions, resets on success or replacement, and treats write_thrash as qualifying content-changing writes to one normalized jail path in a sliding 10-minute window. Amended 2026-10-09 (DL-181): the UI-only terminal actions include moving a terminal tab between panels, collapsing, maximizing or hiding its panel, applying a named layout, changing its appearance, find, copy mode, taking over, handing back, and granting or denying an agent's write (Plans/Section15_MVP_Promoted_Features_Spec.md#SMPFS-180, #SMPFS-182); none of them is a shell invocation or a shell failure.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "T-001", "SP-001", "UCC-001", "F2-086", "CBP-003", "DL-181"], unblocks: [], acceptance_criteria: ["RM-022 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "A shell_failure count rises only for an actual executed canonical shell invocation failure on one normalized fingerprint, and a denial or a UI-only terminal action does not raise it.", "The count resets on success or replacement, so the next failure after a success starts counting from one.", "A write_thrash counts qualifying content-changing writes to one normalized jail path in a sliding 10-minute window, and a denied, blocked or no-diff write does not count."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "dae_kill_counting_drift", reasoning_tier: "standard", context_scope: "kill_conditions", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "dae_shell_write_thrash_counting", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0027"], preserved_exact_tokens: ["kill.shell_failure", "kill.write_thrash", "canonical shell fingerprint", "terminal_session_id", "shell-fingerprint", "terminal-normalized", "/replace/stop", "sliding 10-minute window"], negative_constraints: ["Policy denials, FileSafe blocks, validation failures, missing execution due to policy, and synthesized reconciler closures do not count as shell failures.", "Denied, blocked, no-diff, rollback, and Puppet-Master-owned post-processing writes do not count."], preserved_contractrefs: ["ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md, ContractName:Plans/UI_Command_Catalog.md", "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/storage-plan.md"], compatibility_only_notes: ["Compatibility labels are canonicalized here: shell-fingerprint, terminal-normalized, and /replace/stop."], stale_retired_dispositions: ["Amended 2026-10-09 (DL-181): the panel, appearance and agent-handover actions of the terminal tab are UI-only and never count as shell failures."], owner_hints: ["Plans/Run_Modes.md", "Plans/Tools.md", "Plans/storage-plan.md", "Plans/UI_Command_Catalog.md", "Plans/FileSafe.md", "Plans/CLI_Bridged_Providers.md"]}
```

### RM-023 - DAE Mandatory End-Of-Run Scans

```yaml
{plan_unit_id: "RM-023", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Every DAE terminal outcome runs mandatory FileSafe write-scope audit, security-filter scan, and diff reconciliation before finalization. For accepted No guards, record in-jail scope and sensitivity observations without failing the scan or withholding reconciliation solely on them; scan failure escalates to done.failed with kill.post_scan_failure and persists scan name/details in stop-reason metadata.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "F2-086", "CBP-003", "CV-215"], unblocks: [], acceptance_criteria: ["RM-023 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "Every DAE terminal outcome runs the FileSafe write-scope audit, the security-filter scan and diff reconciliation before finalization.", "A scan failure ends the run as done.failed with kill.post_scan_failure, and the stop-reason metadata names the scan and its details.", "When an accepted No guards run produces only in-jail write-scope and sensitivity observations, it records those observations without failing the scan or withholding actual-diff reconciliation on that basis."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "post_scan_gap", reasoning_tier: "standard", context_scope: "kill_conditions", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "dae_mandatory_end_of_run_scans", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0028"], preserved_exact_tokens: ["FileSafe write-scope audit", "Security-filter scan", "Diff reconciliation", "done.failed", "kill.post_scan_failure", "scan_name = \"diff_reconciliation\""], negative_constraints: ["DAE terminal outcomes must not finalize before mandatory end-of-run scans complete."], preserved_contractrefs: ["ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/CLI_Bridged_Providers.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/FileSafe.md", "Plans/CLI_Bridged_Providers.md"]}
```

### RM-024 - Run Outcome Taxonomy

```yaml
{plan_unit_id: "RM-024", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Every run terminates with exactly one canonical outcome from done.ok, done.failed, done.deferred, done.rotated, done.gutter, done.cancelled, or done.crashed, recorded in terminal done event and persisted through EventRecord/seglog without treating user cancellation or reveal-only terminal actions as generic failure or new runtime identity.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "CV-215", "SP-001", "T-001", "UCC-001"], unblocks: [], acceptance_criteria: ["RM-024 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "A user cancellation that flushes durably and passes all required post-scans yields done.cancelled. The terminal done event carries the outcome into the seglog.", "On a cancellation with no competing scan failure, a failed durability flush produces a diagnostic and done.crashed.", "On a durably flushed DAE cancellation, a failed mandatory end-of-run scan escalates the terminal outcome to done.failed with kill.post_scan_failure.", "Revealing an existing terminal session or clearing its scrollback adds no run outcome.", "A run that reaches termination records one canonical terminal outcome in the done event persisted through EventRecord and seglog."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "outcome_taxonomy_drift", reasoning_tier: "standard", context_scope: "run_outcomes", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "run_outcome_taxonomy", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0029"], preserved_exact_tokens: ["done.ok", "done.failed", "done.deferred", "done.rotated", "done.gutter", "done.cancelled", "done.crashed", "done.payload.status", "done.payload.outcome", "terminal_session_id"], negative_constraints: ["done.failed is not a catch-all for intentionally requested stop paths.", "Clearing scrollback or revealing an existing terminal session does not mint a new run outcome."], preserved_contractrefs: ["ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, PolicyRule:Decision_Policy.md§2", "ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/storage-plan.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Contracts_V0.md", "Plans/Tools.md", "Plans/storage-plan.md", "Plans/UI_Command_Catalog.md", "Plans/Section15_MVP_Promoted_Features_Spec.md"]}
```

### RM-025 - Terminal Stop-Reason Refinements

```yaml
{plan_unit_id: "RM-025", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Runtime stop-reason refinements preserve kill.budget_exceeded for pre-dispatch budget prevention, done.budget_exceeded for post-response overrun after durable usage recording, and done.task_timeout for elapsed-budget exhaustion after graceful teardown; kill.task_timeout is internal-only bookkeeping and done.timeout is retired.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "CV-215", "SP-001"], unblocks: [], acceptance_criteria: ["RM-025 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "kill.budget_exceeded stays the pre-dispatch budget-prevention reason, and done.budget_exceeded stays the post-response overrun reason recorded after durable usage recording.", "done.task_timeout is emitted for elapsed-budget exhaustion after graceful teardown.", "kill.task_timeout stays internal bookkeeping and is not emitted as the consumer-facing terminal alias, and done.timeout is retired."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "stop_reason_drift", reasoning_tier: "standard", context_scope: "run_outcomes", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "terminal_stop_reason_refinements", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0030"], preserved_exact_tokens: ["kill.budget_exceeded", "done.budget_exceeded", "done.task_timeout", "kill.task_timeout", "done.timeout", "run.completed"], negative_constraints: ["kill.task_timeout MUST NOT be emitted as the consumer-facing terminal alias.", "Consumers MUST NOT collapse post-response budget overruns back into pre-dispatch naming."], preserved_contractrefs: ["ContractRef: ContractName:Plans/usage-feature.md, ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md", "ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Executor_Protocol.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/Contracts_V0.md", "ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Run_Modes.md, ContractName:Plans/Architecture_Invariants.md"], compatibility_only_notes: [], stale_retired_dispositions: ["done.timeout is retired as a synonym."], owner_hints: ["Plans/Run_Modes.md", "Plans/usage-feature.md", "Plans/storage-plan.md", "Plans/Contracts_V0.md", "Plans/orchestrator-subagent-integration.md", "Plans/Executor_Protocol.md"]}
```

### RM-026 - Context Overlay And Rotation Effects

```yaml
{plan_unit_id: "RM-026", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Run mode controls context overlays and rotation: ask uses read_only, plan uses read_only plus plan_output_scaffold_v1, regular/yolo use full_execution, read-only children and rotated follow-ups may narrow but never widen to full_execution, and ask/plan remain rotation-ineligible after deterministic compaction.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "SP-001", "PS-001"], unblocks: [], acceptance_criteria: ["RM-026 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "An ask run uses read_only, and a plan run uses read_only plus plan_output_scaffold_v1.", "A regular or yolo run uses full_execution, and a read-only child or rotated follow-up may narrow that overlay but never widens back to full_execution.", "ask and plan stay rotation-ineligible after deterministic compaction, so a run in either mode does not rotate.", "read_only excludes mutation-authority metadata, so a read-only context carries none of it."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "context_overlay_drift", reasoning_tier: "standard", context_scope: "context_management", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "context_overlay_rotation_effects", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0031"], preserved_exact_tokens: ["read_only", "read_only + plan_output_scaffold_v1", "full_execution", "done.rotated", "Injected Context", "Rotation decision boundary"], negative_constraints: ["read_only excludes mutation-authority metadata.", "Child/subagent/rotated follow-up runs inherit the parent effective overlay and may narrow but MUST NOT widen a read-only overlay into full_execution.", "ask and plan are rotation-ineligible."], preserved_contractrefs: ["ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FileSafe.md, ContractName:Plans/Run_Modes.md", "ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Prompt_Pipeline.md", "Plans/FileSafe.md", "Plans/Contracts_V0.md", "Plans/storage-plan.md", "Plans/Permissions_System.md"]}
```

### RM-027 - OpenCode Reference Boundary

```yaml
{plan_unit_id: "RM-027", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "OpenCode material is reference-only background for run modes; PM is not normatively based on OpenCode, and PM owner docs resolve mode, approval, TODO, and web-tool semantics when external baselines conflict.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "PS-001"], unblocks: [], acceptance_criteria: ["RM-027 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "external_reference_drift", reasoning_tier: "standard", context_scope: "external_reference_boundary", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "opencode_reference_boundary", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0032"], preserved_exact_tokens: ["OpenCode baseline", "reference-only background", "PM is not “based on” OpenCode", "mode, approval, TODO, and web-tool semantics"], negative_constraints: [], preserved_contractrefs: ["ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/assistant-chat-design.md"], compatibility_only_notes: ["OpenCode material is reference-only background. Puppet Master run-mode semantics are PM-owned canon."], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Permissions_System.md", "Plans/assistant-chat-design.md"]}
```

### RM-028 - Cross-Mode Read-Only Search

```yaml
{plan_unit_id: "RM-028", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Mode selection does not remove read-only repository search: agents and delegated read-only children may use grep in every runtime mode subject to the tool registry and permission policy while mutation remains bounded by the active mode ceiling.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "T-001", "PS-001"], unblocks: [], acceptance_criteria: ["RM-028 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "An agent or a delegated read-only child may use grep in every runtime mode, subject to the tool registry and permission policy.", "Mutation stays bounded by the active mode ceiling, so grep use in a read-only mode adds no mutation capability."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "read_tool_permission_drift", reasoning_tier: "standard", context_scope: "mode_tooling_deltas", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "cross_mode_read_only_search", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0033"], preserved_exact_tokens: ["grep", "read-only repository search", "tool registry", "permission policy", "authority ceiling"], negative_constraints: [], preserved_contractrefs: ["ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Tools.md, ContractName:Plans/Permissions_System.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Tools.md", "Plans/Permissions_System.md"]}
```

### RM-029 - Ask And Plan Mode Tooling Deltas

```yaml
{plan_unit_id: "RM-029", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "ask may launch delegated read-only research children but no execution or mutation children; plan remains read-first with explicit planning artifacts, TODO projection, read/navigation LSP, limited read-only task tooling, and ask-gated websearch/webfetch/webextract/webresearch/webcrawl/webmap rather than a silent auto-deny shell.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "T-001", "PS-001", "ACD-006"], unblocks: [], acceptance_criteria: ["RM-029 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "An ask run may launch delegated read-only research children but no execution or mutation children.", "A plan run keeps read-first task tooling through todoread and todowrite plus read and navigation LSP.", "In plan mode the web tools websearch, webfetch, webextract, webresearch, webcrawl and webmap are ask-gated rather than silently auto-denied."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "read_only_tooling_drift", reasoning_tier: "standard", context_scope: "mode_tooling_deltas", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "ask_plan_tooling_deltas", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0034", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0035"], preserved_exact_tokens: ["todoread", "todowrite", "task", "lsp", "/web", "websearch", "webfetch", "webextract", "webresearch", "webcrawl", "webmap", "Deep Plan"], negative_constraints: ["ask may not launch execution or mutation children.", "Plan mode is not a silent auto-deny shell around web tools."], preserved_contractrefs: ["ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/assistant-chat-design.md", "ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Permissions_System.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Tools.md", "Plans/Permissions_System.md", "Plans/assistant-chat-design.md"]}
```

### RM-030 - Regular Yolo And Crew Authority Deltas

```yaml
plan_unit_id: RM-030
unit_type: requirement
status: accepted
owner_doc: Plans/Run_Modes.md
canonical_text: regular and yolo permit child work only under actual parent/receiver capability ceilings, provider
  restrictions and the Copilot-native routing exception. Crew stays an overlay, including app Crew. A child
  may consume the parent's exact build-grant subset for its admitted Project/run/task but cannot issue, widen
  or transfer it; a message never changes the receiver mode.
gui_related: false
gui_classification_reason: This unit preserves backend, runtime, policy, storage, provider, or ownership requirements
  rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- T-001
- PS-001
- CBP-003
- ACD-006
- RM-053
- PS-148
unblocks: []
acceptance_criteria:
- RM-030 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "A regular or yolo run permits child work only under the actual parent and receiver capability ceilings, provider restrictions and the Copilot-native routing exception."
- "A Project Orchestrator child may consume the parent's exact build-grant subset only when its admitted Project, run and task all match, and it cannot issue, widen or transfer that grant."
- "Crew stays an overlay over the current parent mode, including app Crew, and is not a separate runtime mode."
- "A message never changes the receiver mode."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: execution_authority_drift
reasoning_tier: standard
context_scope: mode_tooling_deltas
implementation_surfaces:
- Plans/Run_Modes.md
node_compile_hint:
  mode: regular_yolo_crew_authority_deltas
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0036
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0037
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0038
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N4/Q11/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "Isnt orchestrator
  going to need a lot of permissions to fully build an entire platform from plans that the planning wizard
  makes? Its hands off from the human in that process so I would think so."'
preserved_exact_tokens:
- regular
- yolo
- Copilot-native routing exception
- Crew is an overlay
- FinalGUISpec
negative_constraints:
- yolo still cannot bypass child capability narrowing, provider restrictions, or the Copilot-native routing
  exception.
- Crew is an overlay over the current parent mode, not a separate runtime mode.
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/Models_System.md, ContractName:Plans/Permissions_System.md'
- 'ContractRef: ContractName:Plans/Models_System.md, ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Permissions_System.md'
- 'ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/assistant-chat-design.md,
  ContractName:Plans/FinalGUISpec.md'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Run_Modes.md
- Plans/Tools.md
- Plans/Models_System.md
- Plans/Permissions_System.md
- Plans/CLI_Bridged_Providers.md
- Plans/orchestrator-subagent-integration.md
- Plans/FinalGUISpec.md
```

### RM-031 - Strategy And Determinism Acceptance Criteria

```yaml
{plan_unit_id: "RM-031", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Acceptance criteria AC-01 through AC-03 require HTE provider tool_use to kill with kill.hte_tool_observed, DAE end-of-run scans to run for every terminal outcome with scan failures escalating to done.failed, and identical inputs to deterministically produce the same mode/strategy pair.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "T-001", "CBP-003", "CV-215"], unblocks: [], acceptance_criteria: ["RM-031 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "In HTE strategy, the first provider-originated tool_use observed during HTE triggers kill.hte_tool_observed, and when shutdown flushes durably with no independent crash the run terminates with done.failed.", "For DAE terminal finalization outside startup crash recovery, mandatory end-of-run scans run before terminal finalization, and an actual scan failure escalates the outcome to done.failed when all required shutdown flushes succeed and no independent crash intervenes. In an accepted No guards run, in-jail write-scope and sensitivity observations alone do not fail the scan.", "Given identical run envelope, config and provider policy inputs, mode and strategy selection produces the same mode and strategy pair."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "acceptance_criteria_loss", reasoning_tier: "standard", context_scope: "acceptance_criteria", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "strategy_determinism_acceptance_criteria", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0039"], preserved_exact_tokens: ["AC-01", "AC-02", "AC-03", "kill.hte_tool_observed", "done.failed", "mode, strategy"], negative_constraints: ["Mode selection is deterministic for identical run envelope and config inputs."], preserved_contractrefs: ["ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Progression_Gates.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Tools.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Contracts_V0.md", "ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/FileSafe.md", "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Run_Modes.md", "ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/CLI_Bridged_Providers.md", "ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/UI_Command_Catalog.md", "ContractRef: ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/storage-plan.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Progression_Gates.md", "Plans/Tools.md", "Plans/Contracts_V0.md"]}
```

### RM-032 - Read-Only FileSafe Budget And Outcome Acceptance Criteria

```yaml
{plan_unit_id: "RM-032", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Acceptance criteria AC-04 through AC-07 require ask/plan project-file mutations to be blocked by permissions, No pauses to enforce FileSafe guards and acceptance of the user-visible warning for No guards to permit the three AC-05 cases with recovery and independent checks intact, budgets to be enforced regardless of mode, and exactly one outcome to be recorded in done and persisted to seglog.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "PS-001", "F2-086", "SP-001", "CV-215"], unblocks: [], acceptance_criteria: ["RM-032 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "In ask and plan modes, a write attempt to a project file is blocked by the permission layer, not merely by FileSafe, so no project-file mutation occurs.", "In the No pauses YOLO choice, each configured FileSafe guard is enforced for the destructive command, sensitive-file read and out-of-root in-jail write, while after the user accepts the No guards warning FileSafe allows the same three without prompting, leaving independent permission checks intact.", "A No guards run keeps its pre-write safe points, logs and receipts on, and its mandatory DAE scans and actual jail diff reconciliation run.", "Budget limits are enforced in every mode: exceeding max_nesting_depth, max_total_spawned_agents or max_tool_rounds ends the run with kill.recursion_depth, kill.agent_count or kill.tool_round_limit, a pre-request estimate over the remaining budget stops with kill.budget_exceeded before dispatch, elapsed task-budget exhaustion runs the graceful teardown before termination, and a post-response cost overrun on a run that finalizes without a crash or durability loss has its usage recorded durably before finalization; concurrency caps queue rather than kill, and warn_budget_pct only warns.", "A finalized run reports exactly one canonical taxonomy outcome in its normalized done event. When the terminal-history writer meets the exact family, schema, producer, authorization and original-custody gates and native writer enablement is available, seglog records the same outcome through the owner's append and first-receipt contract, not as a separate done EventRecord."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "acceptance_criteria_loss", reasoning_tier: "standard", context_scope: "acceptance_criteria", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "read_only_filesafe_budget_outcome_acceptance", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0039"], preserved_exact_tokens: ["AC-04", "AC-05", "AC-06", "AC-07", "user-visible warning", "seglog"], negative_constraints: ["In ask and plan modes, no project-file mutation may occur.", "Only acceptance of the user-visible warning admits No guards; guarded yolo retains FileSafe enforcement."], preserved_contractrefs: ["ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Progression_Gates.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Tools.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Contracts_V0.md", "ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/FileSafe.md", "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Run_Modes.md", "ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/CLI_Bridged_Providers.md", "ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/UI_Command_Catalog.md", "ContractRef: ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/storage-plan.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Permissions_System.md", "Plans/FileSafe.md", "Plans/Progression_Gates.md", "Plans/Contracts_V0.md", "Plans/storage-plan.md"]}
```

### RM-033 - UI Workflow Runtime Normalization Acceptance Criterion

```yaml
{plan_unit_id: "RM-033", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Acceptance criterion AC-08 requires UI/workflow state to normalize deterministically into the canonical runtime mode enum before strategy selection, and Interview, BrainStorm, and Crew must not create additional runtime mode values.", gui_related: true, gui_classification_reason: "This unit preserves user-visible GUI, UI, surface, workflow, or visual presentation requirements.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "ACD-008", "CV-002", "CV-006", "UCC-001"], unblocks: [], acceptance_criteria: ["RM-033 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "After Settings safety/profile and the parent ceiling are resolved, otherwise-admissible surface states normalize before strategy selection: Ask to ask, Plan and Deep Plan to plan; Agent, Debug, and execute from Interview, BrainStorm or Crew with standard approvals to regular; Debug, Agent, BrainStorm or Crew with explicit YOLO posture to yolo; and every new Interview resolves to regular even with a remembered YOLO default.", "Interview, BrainStorm and Crew add no runtime mode values: each of their runs records one of ask, plan, regular or yolo as its runtime mode.", "Repeating normalization for the same UI/workflow state yields the same runtime mode value."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "ui_runtime_mapping_drift", reasoning_tier: "standard", context_scope: "acceptance_criteria_gui", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "ui_workflow_runtime_normalization_acceptance", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0039"], preserved_exact_tokens: ["AC-08", "UI/workflow state", "Interview", "BrainStorm", "Crew", "canonical runtime mode enum"], negative_constraints: ["Interview, BrainStorm, and Crew MUST NOT create additional runtime mode values."], preserved_contractrefs: ["ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Progression_Gates.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Tools.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Contracts_V0.md", "ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/FileSafe.md", "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Run_Modes.md", "ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/CLI_Bridged_Providers.md", "ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/UI_Command_Catalog.md", "ContractRef: ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/storage-plan.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Contracts_V0.md", "Plans/assistant-chat-design.md", "Plans/UI_Command_Catalog.md"]}
```

### RM-034 - DAE Provider Policy Acceptance Criteria

```yaml
{plan_unit_id: "RM-034", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Acceptance criteria AC-09 and AC-10 require regular mode with dae disallowed to fall back to HTE while persisting regular_dae_disallowed, and yolo with dae disallowed to fail before provider spawn with yolo_requires_dae_provider rather than silently downgrading.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "CBP-003", "CBP-005", "CV-215"], unblocks: [], acceptance_criteria: ["RM-034 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "In regular mode with cli_bridged_strategy dae and dae_allowed not true, an otherwise admissible run falls back to HTE and persists strategy_resolution_reason regular_dae_disallowed.", "In yolo mode with dae_allowed not true, startup fails before provider spawn with stop_reason yolo_requires_dae_provider, no run.started is written, and the run does not continue on HTE."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "dae_policy_drift", reasoning_tier: "standard", context_scope: "acceptance_criteria", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "dae_provider_policy_acceptance", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0039"], preserved_exact_tokens: ["AC-09", "AC-10", "cli_bridged_strategy = \"dae\"", "regular_dae_disallowed", "yolo_requires_dae_provider"], negative_constraints: ["yolo MUST NOT silently downgrade to HTE when provider dae_allowed is not true."], preserved_contractrefs: ["ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Progression_Gates.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Tools.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Contracts_V0.md", "ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/FileSafe.md", "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Run_Modes.md", "ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/CLI_Bridged_Providers.md", "ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/UI_Command_Catalog.md", "ContractRef: ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/storage-plan.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/CLI_Bridged_Providers.md"]}
```

### RM-035 - Kill Counting And Context Inheritance Acceptance Criteria

```yaml
{plan_unit_id: "RM-035", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Acceptance criteria AC-11 through AC-13 preserve exact shell-failure counting exclusions, write-thrash counting exclusions, and child/subagent/rotated context overlay inheritance without widening read-only parents into full_execution.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "T-001", "SP-001", "F2-086", "CV-215"], unblocks: [], acceptance_criteria: ["RM-035 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "kill.shell_failure counts only actually executed shell failures for one canonical shell fingerprint: a policy denial, a FileSafe block or a UI-only terminal action leaves that streak unchanged, and a different executed shell fingerprint does not increment that streak and resets the previous fingerprint's streak.", "kill.write_thrash counts only qualifying content-changing writes to one normalized file identity within a sliding 10-minute window, so writes to different files, aged-out writes and denied, blocked or no-diff operations do not trigger the ceiling.", "A child, subagent or rotated follow-up run inherits the parent effective context overlay and may narrow it, and no child, subagent or rotated follow-up of an ask or plan parent widens to full_execution."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "acceptance_criteria_loss", reasoning_tier: "standard", context_scope: "acceptance_criteria", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "kill_counting_context_inheritance_acceptance", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0039"], preserved_exact_tokens: ["AC-11", "AC-12", "AC-13", "canonical shell fingerprint", "sliding 10-minute window", "full_execution"], negative_constraints: ["Policy denials, FileSafe blocks, UI-only terminal actions, and different shell fingerprints MUST NOT increment the same streak.", "Writes to different files, aged-out writes, and denied / blocked / no-diff operations MUST NOT trigger the ceiling.", "A read-only parent run ask or plan MUST NOT widen into full_execution context in any child run."], preserved_contractrefs: ["ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Progression_Gates.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Tools.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Contracts_V0.md", "ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/FileSafe.md", "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Run_Modes.md", "ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/CLI_Bridged_Providers.md", "ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/UI_Command_Catalog.md", "ContractRef: ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/storage-plan.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Tools.md", "Plans/storage-plan.md", "Plans/FileSafe.md", "Plans/Contracts_V0.md"]}
```

### RM-036 - Terminal Session Identity Acceptance Criteria

```yaml
{plan_unit_id: "RM-036", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Acceptance criteria AC-14 and AC-15 preserve terminal identity behavior: Open in Terminal and Show Terminal reveal the existing terminal_session_id when available, explicit restart or replacement mints a new terminal_session_id, and clear-scrollback/reveal-only actions preserve current runtime identity.", gui_related: true, gui_classification_reason: "This unit preserves user-visible GUI, UI, surface, workflow, or visual presentation requirements.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "UCC-001", "SP-001"], unblocks: [], acceptance_criteria: ["RM-036 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "When a shell-backed invocation is bound to a terminal session, Open in Terminal reveals that same terminal_session_id while the session still exists instead of spawning a duplicate shell.", "Show Terminal on a live binding with an existing tab focuses the tab for that terminal_session_id without spawning a duplicate shell.", "An explicit terminal restart or replacement mints a new terminal_session_id.", "Clear-scrollback and reveal-only actions preserve the current terminal runtime identity."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "terminal_identity_drift", reasoning_tier: "standard", context_scope: "acceptance_criteria_gui", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "terminal_session_identity_acceptance", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0039"], preserved_exact_tokens: ["AC-14", "AC-15", "Open in Terminal", "Show Terminal", "terminal_session_id", "clear-scrollback"], negative_constraints: ["Open in Terminal or Show Terminal MUST reveal the same terminal_session_id when it still exists instead of spawning a duplicate shell."], preserved_contractrefs: ["ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Progression_Gates.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Tools.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/Contracts_V0.md", "ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/FileSafe.md", "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/Run_Modes.md", "ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Run_Modes.md, ContractName:Plans/CLI_Bridged_Providers.md", "ContractRef: ContractName:Plans/Tools.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/FileSafe.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/UI_Command_Catalog.md", "ContractRef: ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/storage-plan.md", "ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/storage-plan.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Section15_MVP_Promoted_Features_Spec.md", "Plans/UI_Command_Catalog.md", "Plans/storage-plan.md"]}
```

### RM-037 - Failure Classification And Failover Continuity

```yaml
{plan_unit_id: "RM-037", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Run modes do not replace shared failure_class or blocked_reason_code taxonomy; failover reason codes hard_exhaustion_failover, auth_failure_failover, workspace_deactivated_failover, model_unsupported_failover, and provider_unhealthy_failover remain stable in the original attempt’s reason_codes or owning runtime/audit envelope. Account-selection reasons in requested/effective snapshots use Multi-Account.md §5. Mode changes preserve both original records.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "PS-001", "SP-001"], unblocks: [], acceptance_criteria: ["RM-037 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "Run modes keep the shared failure_class and blocked_reason_code taxonomy, so a mode does not reclassify a failure under its own naming.", "The original attempt keeps hard_exhaustion_failover, auth_failure_failover, workspace_deactivated_failover, model_unsupported_failover or provider_unhealthy_failover in reason_codes or the owning runtime or audit envelope.", "A mode change leaves both the original attempt’s failover reason and the recorded account-selection reasons in the requested and effective snapshots intact."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "failure_taxonomy_drift", reasoning_tier: "standard", context_scope: "blocked_recovery", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "failure_classification_failover_continuity", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0040", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0041"], preserved_exact_tokens: ["failure_class", "blocked_reason_code", "hard_exhaustion_failover", "auth_failure_failover", "workspace_deactivated_failover", "model_unsupported_failover", "provider_unhealthy_failover", "reason_codes[]"], negative_constraints: ["Run mode does not replace runtime failure classification.", "Changing from ask or plan to an execution-capable mode does not rewrite the original failover reason."], preserved_contractrefs: ["ContractRef: ContractName:Plans/Multi-Account.md, ContractName:Plans/Models_System.md, ContractName:Plans/usage-feature.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Multi-Account.md", "Plans/Models_System.md", "Plans/usage-feature.md"]}
```

### RM-038 - Headless Ask Denial And Counter Exclusion

```yaml
{plan_unit_id: "RM-038", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Headless ask denial remains explicit and non-magical: when tool policy resolves to ask and no interactive approval path exists, headless_ask_denied is blocked/denied rather than auto-retry, and blocked outcomes do not count as qualifying writes or retryable provider errors.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "PS-001", "T-001", "F2-086", "CV-215"], unblocks: [], acceptance_criteria: ["RM-038 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "When tool policy resolves to ask and no interactive approval path exists, the run records headless_ask_denied as a blocked/denied outcome rather than an auto-retry.", "A blocked outcome does not count as a qualifying write, so no write-thrash count moves for it.", "A blocked outcome does not count as a retryable provider error, so the run's retryable error count is unchanged by it."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "blocked_retry_drift", reasoning_tier: "standard", context_scope: "blocked_recovery", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "headless_ask_denial_counter_exclusion", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0042", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0043"], preserved_exact_tokens: ["headless_ask_denied", "blocked outcomes", "qualifying writes", "retryable provider errors", "max_retryable_errors", "provider_transient"], negative_constraints: ["headless_ask_denied is a blocked/denied outcome, not an auto-retry class.", "Blocked outcomes do not count as qualifying writes.", "Blocked outcomes do not count as retryable provider errors."], preserved_contractrefs: [], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Tools.md", "Plans/Permissions_System.md", "Plans/FileSafe.md"]}
```

### RM-039 - Safe-Point Applicability And Addendum Acceptance

```yaml
plan_unit_id: RM-039
unit_type: requirement
status: accepted
owner_doc: Plans/Run_Modes.md
canonical_text: Mutation-capable regular/yolo attempts use the same scope-bound pre-write safe points before
  risky mutation, for application and Project roots alike. ask/plan need none for ordinary read-only planning/inspection.
  Mode or build-grant authority never substitutes for a required safe point; permission/root/recovery gates
  and blocked-counter semantics remain independent.
gui_related: false
gui_classification_reason: This unit preserves backend, runtime, policy, storage, provider, or ownership requirements
  rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- F2-086
- T-001
- PS-001
- RM-053
- F2-213
unblocks: []
acceptance_criteria:
- RM-039 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "A mutation-capable regular or yolo attempt takes a scope-bound pre-write safe point before risky mutation, for an application root and for a Project root alike."
- "An ask or plan run needs no safe point for ordinary read-only planning or inspection."
- "Mode or build-grant authority does not stand in for a required safe point."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: safe_point_drift
reasoning_tier: standard
context_scope: safe_points
implementation_surfaces:
- Plans/Run_Modes.md
node_compile_hint:
  mode: safe_point_applicability_addendum_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0044
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0045
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards N6/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "Isnt orchestrator
  going to need a lot of permissions to fully build an entire platform from plans that the planning wizard
  makes? Its hands off from the human in that process so I would think so."'
preserved_exact_tokens:
- Runtime safe points
- mutation-capable attempts
- Run modes do not invent alternative retry taxonomies
- Safe-point creation follows execution authority
negative_constraints:
- ask and plan do not require mutation safe points for ordinary planning/inspection work.
- Safe-point creation follows execution authority, not generic run existence.
preserved_contractrefs: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Run_Modes.md
- Plans/FileSafe.md
- Plans/Tools.md
- Plans/Permissions_System.md
```

### RM-040 - Worktree Binding Across Modes

```yaml
{plan_unit_id: "RM-040", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "All Assistant Chat modes operate within the active thread worktree when one is bound: Ask reads, Agent edits, Plan/Deep Plan executes plans, and Debug targets the worktree; mode transitions do not change worktree binding because binding is thread-level, not mode-level.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "ACD-006", "UCC-001"], unblocks: [], acceptance_criteria: ["RM-040 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "In a thread with a bound worktree every Assistant Chat mode operates within that worktree, so Ask reads, Agent edits and Debug targets it, while Plan and Deep Plan plan there read-only toward task files.", "A mode transition leaves the worktree binding unchanged, because binding is a thread-level property rather than a mode-level one."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "worktree_binding_drift", reasoning_tier: "standard", context_scope: "worktree_runtime_modes", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "worktree_binding_across_modes", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0046", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0047", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0048"], preserved_exact_tokens: ["Ask, Agent, Plan, Deep Plan, Debug", "thread-level property", "not a mode-level property", "worktree binding"], negative_constraints: ["Mode transitions do not change worktree binding."], preserved_contractrefs: ["ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/UI_Command_Catalog.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/assistant-chat-design.md", "Plans/Executor_Protocol.md", "Plans/UI_Command_Catalog.md"]}
```

### RM-041 - Worktree GUI Controls Across Modes

```yaml
{plan_unit_id: "RM-041", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Worktree commands cmd.chat.worktree.* remain available in all modes subject to when-clauses, and the worktree header button and dropdown menu are always visible regardless of current mode.", gui_related: true, gui_classification_reason: "This unit preserves user-visible GUI, UI, surface, workflow, or visual presentation requirements.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "ACD-008", "UCC-001"], unblocks: [], acceptance_criteria: ["RM-041 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "worktree_gui_affordance_drift", reasoning_tier: "standard", context_scope: "worktree_runtime_gui", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "worktree_gui_controls_across_modes", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0048"], preserved_exact_tokens: ["cmd.chat.worktree.*", "when-clauses", "worktree header button", "dropdown menu", "always visible"], negative_constraints: [], preserved_contractrefs: ["ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/UI_Command_Catalog.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/assistant-chat-design.md", "Plans/UI_Command_Catalog.md"]}
```

### RM-042 - Blocked Classification Resume And Restore Rules

```yaml
plan_unit_id: RM-042
unit_type: requirement
status: accepted
owner_doc: Plans/Run_Modes.md
canonical_text: Mode changes do not rewrite original blocked classification. Interactive modes may present
  retained approval/auth/clarification; an unsatisfied ask in headless work records headless_ask_denied rather
  than executing. A later actual permission/grant/mode/prerequisite change creates fresh admission evidence
  before retry, without clearing restore-required holds or Stop/pause. Ordinary YOLO publication never enters
  this blocked path merely for a redundant publication yes.
gui_related: false
gui_classification_reason: This unit preserves backend, runtime, policy, storage, provider, or ownership requirements
  rather than visual presentation.
split_recommended: false
depends_on:
- PDS-003
- PDS-004
- PDS-005
- PNC-001
- PS-001
- F2-086
- SP-001
- RM-053
- PS-148
unblocks: []
acceptance_criteria:
- RM-042 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.
- ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired
  dispositions, owner boundaries, and source lineage from the source spans remain preserved.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation
  files, or source code are created by this PlanUnit.
- "A mode change does not rewrite the original blocked classification, so blocked_reason_code after the change is the one recorded before it."
- "An unsatisfied ask in headless work records headless_ask_denied rather than executing the action."
- "A later actual permission, grant, mode or prerequisite change creates fresh admission evidence before retry and does not clear a restore-required hold or a Stop/pause."
- "An ordinary yolo publication does not enter the blocked path merely for a redundant publication yes."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: blocked_recovery_drift
reasoning_tier: standard
context_scope: blocked_recovery
implementation_surfaces:
- Plans/Run_Modes.md
node_compile_hint:
  mode: blocked_classification_resume_restore_rules
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0048
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0049
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0050
- source_ref:projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#3-lane-d; cards Y1/O1–O3
- 'source_ref:share/puppet-master/2026-11-02-projects-pass2/README.md; Jared 2026-11-03: "YOLO mode needs to
  absolutely be able to git push and publish."'
preserved_exact_tokens:
- blocked_reason_code = headless_ask_denied
- mode change plus prerequisite resolution
- new attempt snapshot
- restore-before-rerun
negative_constraints:
- A later mode change does not rewrite the original blocked classification.
- Mode change alone is insufficient when policy requires restore-before-rerun.
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/UI_Command_Catalog.md'
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/Run_Modes.md
- Plans/Permissions_System.md
- Plans/FileSafe.md
- Plans/storage-plan.md
```

### RM-043 - Deferred Waiting Run State

```yaml
{plan_unit_id: "RM-043", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Deferred/waiting run semantics keep a run active while any node is runnable; if no node is runnable but blocked, backoff, or prerequisite-waiting work remains, the run is deferred/waiting rather than terminal, and terminal completion requires no runnable, blocked, backoff, or unresolved prerequisite work.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "CV-215", "SP-001"], unblocks: [], acceptance_criteria: ["RM-043 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "A run stays active while any node of it is runnable.", "When no node is runnable but blocked, backoff or prerequisite-waiting work remains, the run reads deferred/waiting rather than terminal.", "Terminal completion requires no runnable, blocked, backoff or unresolved prerequisite work."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "run_state_taxonomy_drift", reasoning_tier: "standard", context_scope: "blocked_recovery", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "deferred_waiting_run_state", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0051", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0052"], preserved_exact_tokens: ["deferred / Waiting Run Mode Semantics", "runnable", "blocked/backoff/prerequisite-waiting", "Terminal completion"], negative_constraints: ["No-runnable with blocked/backoff/prerequisite-waiting work is deferred/waiting rather than terminal."], preserved_contractrefs: [], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Contracts_V0.md", "Plans/storage-plan.md"]}
```

### RM-044 - Headless Blocked Notice And Status Semantics

```yaml
{plan_unit_id: "RM-044", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Headless blocked discovery emits blocked_notice with blocked_reason_code=headless_ask_denied, surfaces blocked node count in CLI/log or dashboard summaries when available, includes the exact missing permission or approval, and returns status unavailable with reason headless to tool and operation-card consumers when no interactive presenter exists.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "CV-215", "T-001", "UCC-001"], unblocks: [], acceptance_criteria: ["RM-044 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "Headless blocked discovery emits blocked_notice with blocked_reason_code=headless_ask_denied.", "Headless blocked discovery names the exact missing permission or approval, and the blocked node count appears in the CLI, log or dashboard summary when one is available.", "With no interactive presenter, tool and operation-card consumers get status unavailable with reason headless."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "headless_blocked_signal_drift", reasoning_tier: "standard", context_scope: "blocked_recovery", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "headless_blocked_notice_status_semantics", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0053", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0055", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0056"], preserved_exact_tokens: ["blocked_notice", "blocked_reason_code: headless_ask_denied", "blocked node count", "status: \"unavailable\"", "reason: \"headless\"", "operation-card consumers"], negative_constraints: ["Headless contexts must return unavailable/headless rather than presenting unavailable interactive affordances."], preserved_contractrefs: [], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Contracts_V0.md", "Plans/Tools.md", "Plans/UI_Command_Catalog.md"]}
```

### RM-045 - Headless UI Badge And GUI Recovery Exclusions

```yaml
{plan_unit_id: "RM-045", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "If a UI session is attached, headless blocked discovery may surface a dashboard badge or notification; headless contexts must not offer GUI-only recovery actions such as Open in Terminal and must instead provide resume guidance, permission-preset adjustment, interactive mode change, allowed fallback strategy, orchestrator-facing blockage, or abort guidance.", gui_related: true, gui_classification_reason: "This unit preserves user-visible GUI, UI, surface, workflow, or visual presentation requirements.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "ACD-008", "UCC-001", "PS-001"], unblocks: [], acceptance_criteria: ["RM-045 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "A headless context does not offer the GUI-only recovery action Open in Terminal.", "Instead it offers resume guidance, permission-preset adjustment, an interactive mode change, an allowed fallback strategy, orchestrator-facing blockage or abort guidance.", "When a UI session is attached, headless blocked discovery may surface a dashboard badge or notification."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "headless_gui_affordance_drift", reasoning_tier: "standard", context_scope: "blocked_recovery_gui", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "headless_ui_badge_recovery_exclusions", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0053", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0056"], preserved_exact_tokens: ["dashboard badge", "UI session", "Open in Terminal", "resume guidance", "permission-preset adjustment", "interactive mode change", "abort the blocked node"], negative_constraints: ["Do not offer GUI-only recovery actions such as Open in Terminal from a headless context."], preserved_contractrefs: [], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/UI_Command_Catalog.md", "Plans/assistant-chat-design.md", "Plans/Permissions_System.md"]}
```

### RM-046 - Mutation Classifier And Safe-Point Alignment

```yaml
{plan_unit_id: "RM-046", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Run modes do not redefine mutation_capable: the tool registry declares mutation_capable bool default false, the node planner propagates it into node plans, and modes only control whether mutation-capable attempts may occur and therefore whether safe points are relevant.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "T-001", "F2-086", "CV-215"], unblocks: [], acceptance_criteria: ["RM-046 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "The tool registry declares mutation_capable as a bool with default false, and a run mode does not override that declaration.", "A registry-marked mutation-capable tool keeps that classification when the node planner propagates it into a node plan.", "Changing to Ask or Plan cannot authorize a task-file mutation by reclassifying its tool.", "Before an admitted Regular or YOLO mutation-capable attempt executes, Executor creates or attaches a runtime safe point for its execution root, baseline references and replan_generation."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "mutation_classifier_drift", reasoning_tier: "standard", context_scope: "safe_points", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "mutation_classifier_safe_point_alignment", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0054", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0055", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0057"], preserved_exact_tokens: ["mutation_capable", "tool registry", "default false", "node planner", "node plan record", "regular and yolo modes", "ask and plan modes"], negative_constraints: ["Run modes do not override mutation_capable classification."], preserved_contractrefs: ["ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Tools.md, ContractName:Plans/Contracts_V0.md"], compatibility_only_notes: [], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/Executor_Protocol.md", "Plans/Tools.md", "Plans/Contracts_V0.md", "Plans/FileSafe.md"]}
```

### RM-047 - Runtime Identity And Blocked-Policy Continuity

```yaml
{plan_unit_id: "RM-047", unit_type: "requirement", status: "accepted", owner_doc: "Plans/Run_Modes.md", canonical_text: "Runtime identity and blocked-policy continuity require execution_role, requested_account_id, operational_identity, account-switch and pressure ownership, blocked_sequence minting and persistence, startup recovery rehydration/handshake, unchanged DAE jail/approval policy ownership, usage switch-history, and usage execution-role follow-through across mode changes and blocked recovery; cov-159 exact item markers remain lineage evidence.", gui_related: false, gui_classification_reason: "This unit preserves backend, runtime, policy, storage, provider, or ownership requirements rather than visual presentation.", split_recommended: false, depends_on: ["PDS-003", "PDS-004", "PDS-005", "PNC-001", "SP-001", "PS-001", "CBP-003", "CV-215"], unblocks: [], acceptance_criteria: ["RM-047 remains addressable as a fine-grained Run Modes PlanUnit with source-span coverage.", "ContractRefs, anchors or aliases, exact tokens, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage from the source spans remain preserved.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit.", "A mode change or a blocked recovery keeps execution_role, requested_account_id and operational_identity on the run, so those fields are still there afterwards.", "blocked_sequence is minted and persisted for a blocked episode, and startup recovery rehydrates it through the recovery handshake.", "DAE jail and approval policy ownership stays unchanged across the recovery.", "Usage switch-history and usage execution-role follow-through carry across the mode change, so the usage record still names the account switch and the role."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "runtime_identity_drift", reasoning_tier: "standard", context_scope: "runtime_identity", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "runtime_identity_blocked_policy_continuity", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0058", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0059"], preserved_exact_tokens: ["execution_role", "requested_account_id", "operational_identity", "account-switch", "blocked_sequence", "startup recovery handshake", "DAE jail/approval policy", "usage switch-history", "usage execution-role follow-through", "cov-159 exact item present"], negative_constraints: ["Mode changes and blocked recovery must not drop runtime identity or blocked-policy continuity fields."], preserved_contractrefs: [], compatibility_only_notes: ["cov-159 exact item present markers are preserved as source-lineage evidence, not new product vocabulary."], stale_retired_dispositions: [], owner_hints: ["Plans/Run_Modes.md", "Plans/storage-plan.md", "Plans/Permissions_System.md", "Plans/CLI_Bridged_Providers.md", "Plans/usage-feature.md"]}
```

### RM-001 - Run Modes Retired Source-Preserving Bridge

```yaml
{plan_unit_id: "RM-001", unit_type: "compatibility_disposition", status: "retired", owner_doc: "Plans/Run_Modes.md", canonical_text: "RM-001 is retired to migration-lineage-only compatibility disposition after Phase 2B batch 165. Run_Modes-S0001 through Run_Modes-S0059 are covered by fine-grained PlanUnits RM-002 through RM-047 or explicit split coverage, while Run_Modes-S0060, S0061, and S0063 are generated structural/audit dispositions and Run_Modes-S0062 is retired bridge lineage. RM-001 must not re-own or override implementation-facing PlanUnits and must not use source_preserving_planunit compile mode.", gui_related: false, gui_classification_reason: "The live retired bridge is migration/audit metadata only; historical GUI-related bridge tokens remain preserved by span_map and coverage_map.", split_recommended: false, depends_on: ["RM-002", "RM-003", "RM-004", "RM-005", "RM-006", "RM-007", "RM-008", "RM-009", "RM-010", "RM-011", "RM-012", "RM-013", "RM-014", "RM-015", "RM-016", "RM-017", "RM-018", "RM-019", "RM-020", "RM-021", "RM-022", "RM-023", "RM-024", "RM-025", "RM-026", "RM-027", "RM-028", "RM-029", "RM-030", "RM-031", "RM-032", "RM-033", "RM-034", "RM-035", "RM-036", "RM-037", "RM-038", "RM-039", "RM-040", "RM-041", "RM-042", "RM-043", "RM-044", "RM-045", "RM-046", "RM-047"], unblocks: [], acceptance_criteria: ["Run_Modes-S0001 through Run_Modes-S0059 remain mapped to fine-grained PlanUnits RM-002 through RM-047 or explicit split coverage rather than RM-001.", "Run_Modes-S0060, S0061, and S0063 are structurally dispositioned as generated metadata.", "Run_Modes-S0062 is explicitly dispositioned as retired generated bridge lineage.", "RM-001 no longer uses node_compile_hint.mode=source_preserving_planunit.", "No WorkNodes, NodeSeeds, executable queues, final node manifests, production build tasks, implementation files, or source code are created by this PlanUnit."], validation_surfaces: ["python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits", "python3 scripts/pm-plan-index.py validate"], risk_class: "residual_bridge_overreach", reasoning_tier: "standard", context_scope: "run_modes_retired_bridge", implementation_surfaces: ["Plans/Run_Modes.md"], node_compile_hint: {mode: "source_preserving_bridge_retired", create_worknodes: false}, source_lineage: ["Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0060", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0061", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0062", "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Run_Modes-S0063"], preserved_exact_tokens: ["RM-001", "Owner / Consumer Map", "PlanUnits", "Migration Coverage", "source_preserving_planunit", "source_preserving_bridge_retired", "Run_Modes-S0060", "Run_Modes-S0061", "Run_Modes-S0062", "Run_Modes-S0063"], negative_constraints: ["RM-001 must not provide product implementation coverage for Run_Modes-S0001 through Run_Modes-S0059.", "RM-001 must not override RM-002 through RM-047 or structural dispositions.", "RM-001 must not use source_preserving_planunit compile mode after Phase 2B batch 165."], preserved_contractrefs: ["ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md", "ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md'", "ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FileSafe.md, ContractName:Plans/Architecture_Invariants.md'", "ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Commands_System.md, ContractName:Plans/orchestrator-subagent-integration.md'", "ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/FileSafe.md, ContractName:Plans/Prompt_Pipeline.md'", "ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/storage-plan.md'", "ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/Prompt_Pipeline.md'", "ContractRef: ContractName:Plans/Permissions_System.md, ContractName:Plans/FileSafe.md, ContractName:Plans/Prompt_Pipeline.md'", "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Architecture_Invariants.md#INV-009'", "ContractRef: ContractName:Plans/Executor_Protocol.md, ContractName:Plans/assistant-chat-design.md'"], compatibility_only_notes: ["The retired bridge remains only as migration-lineage compatibility metadata; historical ContractRefs, negative constraints, compatibility notes, stale/retired evidence, and GUI-related bridge markers remain preserved in span_map and coverage_map."], stale_retired_dispositions: ["source_preserving_bridge_retired"], owner_hints: ["Plans/Run_Modes.md"]}
```
