# Shard 023: PlanUnits

Source: `Plans/Models_System.md`

Source lines: L1448-L7774

Source SHA256: `25cab78cb65e583869b5da3583480ac9c0192c6f083e081133d1d9b8e509f920`

---

## PlanUnits

### MS-002 - Models SSOT And DRY Compliance Boundary

```yaml
plan_unit_id: MS-002
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Models_System.md is the SSOT for model selection, configuration, and variants. Consumers reference anchors
  such as Plans/Models_System.md#MODEL-ID instead of restating model selection rules or variant definitions.
gui_related: false
gui_classification_reason: The unit covers SSOT scope and governance references rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: models_ssot_dry_boundary
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: models_ssot_dry_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0001
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0003
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0004
preserved_exact_tokens:
- Models System (Canonical SSOT)
- Puppet Master
- Plans/Models_System.md#MODEL-ID
- single canonical source of truth
negative_constraints:
- Default aliases must not be treated as provider availability proof.
- Antigravity `--model` prompt success with an unlisted alias must not mark that alias green because the CLI can fall back to a default model.
compatibility_only_notes:
- Nano Banana aliases remain valid media lookup aliases, but current Antigravity CLI verification does not prove Antigravity media-generation support for them.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md is the single canonical source for model selection, configuration, and variant rules.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-003 - Owner Section Requirements And Reference Inventory

```yaml
plan_unit_id: MS-003
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Canonical owner-section requirements preserve product, runtime, storage, UI, and governance details, while
  SSOT references remain exact inventory pointers and do not replace their owner docs.
gui_related: true
gui_classification_reason: The unit preserves UI/governance reference posture and references Plans/FinalGUISpec.md.
split_recommended: false
depends_on:
- MS-002
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: owner_section_reference_inventory
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: owner_section_reference_inventory
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0002
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0005
preserved_exact_tokens:
- Canonical owner-section requirements
- SSOT references (DRY)
- Plans/Spec_Lock.json
- Plans/auto_decisions.jsonl
- Plans/FinalGUISpec.md
negative_constraints:
- Default media aliases are lookup aliases, not provider availability proof.
- Do not mark Nano Banana, Nanobanana, Imagen, Veo, TTS, or other generated-media aliases green through Antigravity unless the selected provider catalog lists the media model and an E2E generated artifact proof succeeds.
compatibility_only_notes:
- Nano Banana aliases remain valid lookup aliases, but current Antigravity CLI proof does not verify Antigravity generated-media support for them.
stale_retired_dispositions:
- Arbitrary successful `agy --model "Nano Banana"` prompt output is not support evidence because the current Antigravity CLI logs the model as unrecognized and falls back.
owner_boundary_notes:
- This unit preserves reference inventory only; referenced owner docs keep their own contracts.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-004 - Provider Model Precedence Owner Boundary

```yaml
plan_unit_id: MS-004
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Models_System.md owns provider/model precedence across run, seam, package, node, overseer, delegated-subagent,
  and worktree-narrowed surfaces without replacing requested/effective resolver records.
gui_related: false
gui_classification_reason: The unit covers backend/runtime owner boundaries rather than GUI presentation.
split_recommended: false
depends_on:
- MS-002
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: provider_model_precedence_owner_boundary
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: provider_model_precedence_owner_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0006
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0007
preserved_exact_tokens:
- Provider/model precedence and settings resolution
- Scope and owner boundaries
- run
- seam
- package
- node
- overseer
- delegated-subagent
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Adjacent docs consume this owner section and must not replace its provider/model precedence policy.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-005 - Three Axis Settings And Deterministic Precedence

```yaml
plan_unit_id: MS-005
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  The canonical model source order is 1 explicit run-envelope override, 2 scoped owner policy for the
  active execution unit, 3 surface/stage default, 4 manually selected account default, 5 This project
  defaults list when a real Project applies, 6 Everywhere then factory defaults. Skip
  missing/inapplicable sources. Computer defaults, Persona preference, command-saved model, last-used
  state and provider default are not model selection rungs. Account defaults count only when the person
  explicitly sends the run to that account and no earlier source names a model; automatic account
  rotation never activates them. Preserve parent/managed ceilings, runnable routes, capability evidence,
  cost gates, requested/effective identity and resolver reasons. A build policy and a page default retain
  their existing meaning as technical detail. The Settings resolver supplies only the offered levels of
  the list, without inventing a model/effort field merge.
gui_related: false
gui_classification_reason: The unit covers resolver policy and precedence rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-004
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "An explicit run-envelope override outranks a scoped owner policy and a surface or stage default, so a run given an explicit model does not fall to either of them."
- "A missing or inapplicable source is skipped and the next source in the order supplies the model, with no renumbering when a preset is picked."
- "A Persona preference, a command-saved model, a last-used state, a provider default or a Computer default does not select a run's model."
- "A parent or managed ceiling still caps the resolved model when an explicit override asks for more, with the requested and effective values both disclosed."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: three_axis_settings_precedence
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: three_axis_settings_precedence
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0008
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0009
- 'source_ref:projects-pass2-20261103:S2/S3/N12; Jared: "I approve the outstanding questions with their recommended
  settings."; SETTINGS-PROPOSAL.md and PLANS-EDIT-PLAN.md §3 A'
preserved_exact_tokens:
- manual_override
- persona_preference
- scope_policy
- provider_default
- last-used
- requested/effective
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- Ownership transitions between overseer and delegated-subagent levels MUST emit a fresh resolver record instead of silently
  inheriting stale effective state.
owner_boundary_notes:
- Policy remains in the Models owner section and produces requested/effective resolver state.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-006 - Resolver Input And Emit Shape

```yaml
plan_unit_id: MS-006
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: The resolver accepts overrides, defaults, policy, capability, account, worktree, and permission context, then
  emits requested and effective platform, model, variant, auth, account, execution_role, selection_reason, resolver_matrix_entry,
  worker_policy_display, and skipped_persona_controls.
gui_related: false
gui_classification_reason: The unit covers backend resolver input and output shape rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-005
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "One resolution of a run emits a single record holding the requested and effective platform, model, variant, auth mode and account, execution_role, selection_reason, resolver_matrix_entry, worker_policy_display and skipped_persona_controls, so one read shows which model was requested, which one ran and why."
- "Permission ceiling and mutation policy are among the resolver's inputs, and the record it emits carries requested and effective auth mode as two separate values."
- "A control the active provider cannot honor is recorded in skipped_persona_controls with its reason and provider, not shown as applied."
interface_binding:
  provenance: gap
  gap_note: >-
    The resolver's inputs and emitted record are declared while no route, command, function or storage port is
    named for the resolver itself in this document, Prompt_Pipeline or the command catalog. Two neighbouring names
    are not it: models.resolve_plans_to_code_role.v1 is the plans-to-code activation resolver (MS-139) and does
    not cover this general request, and models.storage.capture_role_resolution.v1 is that route's capture
    publisher. Consumers (runtime snapshots, inspectors, owner transitions) are named, but the resolver entry
    point and the port that serves the shared record are still needed; neither is invented here.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: resolver_input_emit_shape
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: resolver_input_emit_shape
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0010
preserved_exact_tokens:
- requested_platform
- effective_model
- skipped_persona_controls[]
- selection_reason
- resolver_matrix_entry
- worker_policy_display
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Runtime snapshots, inspectors, and owner transitions consume the emit shape; later sections elaborate but do not replace
  it.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-007 - Concern Lifecycle And Consumer Boundaries

```yaml
plan_unit_id: MS-007
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Provider/model concerns use active, acknowledged, resolved, dismissed, resolution_kind, and accepted_risk.
  Consumers may disclose proceed, block, retry, and confirmation semantics but do not own selection policy.
gui_related: true
gui_classification_reason: The unit includes user confirmation and concern disclosure behavior that can surface in GUI flows.
split_recommended: false
depends_on:
- MS-006
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A provider/model concern carries exactly one of the states active, acknowledged, resolved or dismissed; a newly created concern has resolution_kind, resolver_ref and resolved_at null; and a resolution_kind that is present is one of fixed, accepted_risk, superseded, merged, split, invalidated, obsoleted_by_patch or obsoleted_by_recovery."
- "A consumer may disclose proceed, block, retry and confirmation semantics but does not own the selection policy."
- "A consumer does not replace Models_System.md as the provider/model selection owner."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: concern_lifecycle_consumer_boundaries
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: concern_lifecycle_consumer_boundaries
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0010
preserved_exact_tokens:
- active
- acknowledged
- resolved
- dismissed
- accepted_risk
- DispatchContext.provider_id
- Provider / Model
- worker_provider
negative_constraints:
- Consumers may disclose concern state but must not replace Models_System.md as provider/model selection owner.
compatibility_only_notes:
- DispatchContext and Run Graph provider/model labels are compatibility labels over the canonical requested/effective snapshot.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/GUI_Rebuild_Requirements_Checklist.md, Executor, Worktree, Run Graph, and Crosswalk consume this policy.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-008 - Requested Effective Identity And Storage Account Continuity

```yaml
plan_unit_id: MS-008
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Requested/effective persona, provider, model, account, runtime, execution-role, and operational identities
  remain distinct, durable, and explicit across storage, contracts, project account context, and provider snapshots.
gui_related: false
gui_classification_reason: The unit covers storage/account/runtime identity fields rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-006
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A run record whose effective persona, provider, model or account differs from the requested ones still carries both sets after a reload, so the record names what was requested and what ran."
- "Runtime and storage account fallback fields stay in the requested and effective disclosure instead of disappearing from it."
- "`requested_persona` and `effective_persona` are the canonical identity fields, with the `_id` variants kept only as compatibility labels."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: requested_effective_identity_account_continuity
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: requested_effective_identity_account_continuity
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0010
preserved_exact_tokens:
- requested_persona
- effective_persona
- _id
- 'provider_id: cursor'
- selected_repo_id
- requested_*
- effective_*
negative_constraints:
- Compatibility _id fields must not collapse requested, effective, account, provider, model, execution role, or operational
  identity into one value.
- Runtime/storage account fallback fields must not disappear from requested/effective disclosure.
compatibility_only_notes:
- _id variants and legacy path references are compatibility labels, not replacement canonical IDs.
stale_retired_dispositions: []
owner_boundary_notes:
- Contracts, storage, GitHub, project-account, and orchestrator docs consume this identity model without re-owning it.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-009 - Execution Unit Defaults Worker Policy And Delegation

```yaml
plan_unit_id: MS-009
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Run, seam, package, node, overseer, and delegated-subagent settings resolve through requested/effective snapshots.
  Easiest, lane-aware, worktree, node-worker, and delegation policies are explicit resolver inputs.
gui_related: false
gui_classification_reason: The unit covers execution-unit settings and delegation policy rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-006
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: execution_unit_defaults_worker_delegation
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: execution_unit_defaults_worker_delegation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0010
preserved_exact_tokens:
- /model/effort/persona
- /package/node
- /easiest
- node-effective
- overseer-effective
- lane-aware
negative_constraints:
- Provider/model defaults must not become ad hoc per-node manual model names outside the resolver record.
compatibility_only_notes:
- Lifecycle events carry the execution-unit provider/model snapshot that made each transition valid.
stale_retired_dispositions: []
owner_boundary_notes:
- Execution settings remain model-owner inputs while package, lane, and worktree docs consume the resolved snapshot.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-010 - Compatibility Cleanup And Stale Tier Routing

```yaml
plan_unit_id: MS-010
unit_type: constraint
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Legacy tier, event, four-tier, TierContext, tier-native, and active-agent vocabulary maps to current execution-unit,
  package/lane, and requested/effective resolver semantics.
gui_related: false
gui_classification_reason: The unit covers compatibility vocabulary and cleanup constraints rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-006
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: compatibility_cleanup_stale_tier_routing
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: compatibility_cleanup_stale_tier_routing
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0010
preserved_exact_tokens:
- TierChanged
- GateStart
- four-tier
- node-graph
- TierContext
- tier-native
negative_constraints:
- Old and new provider/model models cannot remain peer canon in the same surface.
- Owner-of-owners cleanup must not amplify provider/model drift.
compatibility_only_notes:
- Legacy tier, executor, and active-agent terms are compatibility inputs only.
stale_retired_dispositions:
- Legacy tier semantics remain compatibility-only and do not revive tier-native execution semantics.
owner_boundary_notes:
- Models_System.md resolves provider/model wording contradictions into one requested/effective resolver statement.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-011 - GUI Help Labels Receipts And Subject Open Presentation

```yaml
plan_unit_id: MS-011
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Visible labels, help text, receipts, and subject-open presentation may simplify display but remain views over
  canonical requested/effective model state and shared cost, ledger, and artifact-opening identity.
gui_related: true
gui_classification_reason: The unit covers GUI labels, help copy, receipts, tabs, and user-visible subject-open behavior.
split_recommended: false
depends_on:
- MS-006
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_help_receipts_subject_open_presentation
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: gui_help_receipts_subject_open_presentation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0010
preserved_exact_tokens:
- Workers
- Providers & Models
- Execution Identity
- HITL
- 'Temperature: 0.2 -> Honored'
- Show in Usage
- tab_id
negative_constraints:
- Execution copies are not loose GUI hints.
- tab_id must not be reused for side-panel subviews, browser tab IDs, workspace tab IDs, widget slots, or compare-target variants.
- Planning and /output surfaces must not replace the shared subject-open resolver.
compatibility_only_notes:
- UI aliases and simplified labels are presentation compatibility only.
stale_retired_dispositions: []
owner_boundary_notes:
- GUI surfaces consume the model contract and do not create alternate object names.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-012 - Canonical Model ID Grammar And Persistence Boundary

```yaml
plan_unit_id: MS-012
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Stored and runtime model IDs use provider_id/model_id, split only on the first slash, and cannot be rewritten
  by labels, grouping, pooling, or runtime-platform grouping.
gui_related: false
gui_classification_reason: The unit covers stored/runtime identifier grammar rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-002
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: canonical_model_id_grammar
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: canonical_model_id_grammar
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0011
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0012
preserved_exact_tokens:
- MODEL-ID
- provider_id/model_id
- /collision-safe
- split on the first /
negative_constraints:
- Canonical model identifiers must never be rewritten by labels, grouping, family pooling, or runtime-platform grouping.
compatibility_only_notes:
- Contracts may cite the model provider namespace but do not redefine this identifier grammar.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model selection owner while adjacent docs consume the referenced contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/OpenCode_Deep_Extraction.md, ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Prompt_Pipeline.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-013 - Collision Safe GUI Indexing And Display Name Policy

```yaml
plan_unit_id: MS-013
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: GUI may clean labels and use normalized collision-safe internal keys, but meaningful tokens and stored IDs
  remain intact. Duplicate runtime availability is disambiguated with runtime, auth, and billing context.
gui_related: true
gui_classification_reason: The unit covers model picker and display-name behavior.
split_recommended: false
depends_on:
- MS-012
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: collision_safe_gui_display_names
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: collision_safe_gui_display_names
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0012
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0014
preserved_exact_tokens:
- mini
- pro
- flash
- thinking
- cleaned-label
- /runtime/auth-family/billing
negative_constraints:
- GUI disambiguation must not mutate the stored provider_id/model_id.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- FinalGUISpec consumes display policy while Models_System.md owns identifier meaning.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/usage-feature.md, ContractName:Plans/Models_System.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-014 - Runtime Platform Distinction And Usage Evidence Fields

```yaml
plan_unit_id: MS-014
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Model identity and runtime-platform identity are separate. Requested/effective runtime platform, model provider,
  usage source kind, signal confidence, raw model ID, effort, auth family, pool scope, and snapshots remain inspectable.
gui_related: false
gui_classification_reason: The unit covers runtime/platform identity and usage evidence fields rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-012
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: runtime_platform_usage_evidence_fields
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: runtime_platform_usage_evidence_fields
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0013
preserved_exact_tokens:
- requested_runtime_platform_id
- provider_usage_source_kind?
- /API-backed
- gemini_direct
- gemini_cli
- model_id_raw
- effective_runtime_snapshot
negative_constraints: []
compatibility_only_notes:
- model_id_raw, effort, compact_threshold, auth_family, pool_scope, effective_runtime, and effective_runtime_snapshot remain
  inspectable when they affect selection or disclosure.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model selection owner while adjacent docs consume the referenced contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Multi-Account.md, ContractName:Plans/storage-plan.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-015 - Selection Priority And Retired Gemini CLI Evidence

```yaml
plan_unit_id: MS-015
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Selection follows the deterministic requested/effective pipeline and priority table. Concrete provider entries
  resolve before provider families. Gemini CLI precedence and general.plan.modelRouting are retained only as retired
  source-lineage evidence; active CLI-runtime model selection for this lane belongs to Antigravity CLI and other verified
  active provider entries.
gui_related: false
gui_classification_reason: The unit covers resolver selection priority rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-005
- MS-014
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: selection_priority_retired_gemini_cli_evidence
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: selection_priority_retired_gemini_cli_evidence
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0015
preserved_exact_tokens:
- SELECTION-PRIORITY
- --model
- GEMINI_MODEL
- settings.json
- general.plan.modelRouting
negative_constraints:
- Provider family cannot replace a concrete provider entry when the concrete provider is specified.
compatibility_only_notes:
- Gemini CLI precedence tokens are retained only for migration/currentness lineage.
stale_retired_dispositions:
- Gemini CLI selection precedence is not active implementation guidance after CBP-019/CBP-020.
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model selection owner while adjacent docs consume the referenced contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: PolicyRule:Decision_Policy.md§3, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FinalGUISpec.md'
- 'ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/usage-feature.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-016 - Provider And Model Option Scopes

```yaml
plan_unit_id: MS-016
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Provider options live under config.provider.<provider_id>.options. Model options override provider defaults,
  and the standard option field section remains canonical for shared model option metadata.
gui_related: false
gui_classification_reason: The unit covers configuration schema rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-012
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: provider_model_option_scopes
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: provider_model_option_scopes
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0016
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0017
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0018
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0019
preserved_exact_tokens:
- MODEL-OPTIONS
- '[provider.anthropic.options]'
- '[provider.anthropic.models."claude-sonnet-4"]'
- max_output_tokens
- temperature
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Models_System.md owns provider and model option scope.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-017 - Capability Matrix Fields And Data Driven Checks

```yaml
plan_unit_id: MS-017
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Capability metadata covers transport, tool, context-window, max-token, fallback-chain, cache, payload,
  pricing, billing, provenance, and source fields. Checks are data-driven, Gemini Direct and Antigravity CLI remain
  distinct active entries, retired Gemini CLI and platform_specs capability tokens remain source-lineage only, and
  disableCache maps through cache capability fields.
gui_related: false
gui_classification_reason: The unit covers capability metadata and runtime checks rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-016
unblocks: []
acceptance_criteria:
- Capability matrix rows include `context_window_tokens`, `max_input_tokens`, `max_output_tokens`, `effective_context_window_tokens`, and `fallback_chain[]` where applicable.
- Context-window and max-token fields carry provenance and verification/staleness state.
- Fallback chains are ordered, eligibility-gated, and explain selected/rejected candidates.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: capability_matrix_data_driven_checks
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: capability_matrix_data_driven_checks
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0020
preserved_exact_tokens:
- system_role_name
- streaming
- tool_use
- context_window_tokens
- max_input_tokens
- max_output_tokens
- effective_context_window_tokens
- fallback_chain[]
- cache_control
- billing_entity
- billing_source
- disableCache
- Gemini Direct and Gemini CLI remain distinct
negative_constraints:
- Capability checks must not devolve into scattered if-else branches.
- Do not use legacy platform_specs or platform_specs.rs as the active capability source.
- Do not populate fallback chains from platform_specs::fallback_model_ids(platform).
compatibility_only_notes:
- Gemini disableCache compatibility evidence maps through cache_control or cache_with_oauth rather than a hidden provider
  flag.
- platform_specs and platform_specs.rs are retired source-lineage only.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model selection owner while adjacent docs consume the referenced contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Contracts_V0.md'
- 'ContractRef: ContractName:Plans/usage-feature.md, ContractName:Plans/Prompt_Pipeline.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-018 - Dynamic Catalog Discovery And Selectable Unit Snapshots

```yaml
plan_unit_id: MS-018
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: OpenCode models.dev, provider catalog, and cursor-agent models supply model-scoped capability metadata. Snapshots
  preserve requested_default and effective_capabilities for UI, default, and runtime explanation.
gui_related: true
gui_classification_reason: The unit includes selectable-unit snapshots that explain UI defaults and user-visible runtime choices.
split_recommended: false
depends_on:
- MS-017
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: dynamic_catalog_selectable_snapshots
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: dynamic_catalog_selectable_snapshots
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0020
preserved_exact_tokens:
- models.dev
- /catalog
- requested_default
- effective_capabilities
- cursor-agent models
negative_constraints:
- Provider defaults and variants must not be hardcoded when returned IDs and catalog metadata are available.
compatibility_only_notes:
- Retired Gemini CLI capability-entry wording is source-lineage only; current active split is Gemini Direct and Antigravity CLI.
stale_retired_dispositions:
- Active Gemini CLI capability rows are retired by provider-update ledger pldg-20260624-001-provider-updates.
owner_boundary_notes:
- Models_System.md owns catalog-derived capability interpretation.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-019 - System Role Name Mapping

```yaml
plan_unit_id: MS-019
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: system_role_name role mapping is data-driven. OpenAI reasoning uses developer, other listed families use system,
  and bridged adapters align with CLI_Bridged_Providers.
gui_related: false
gui_classification_reason: The unit covers provider adapter role mapping rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-017
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: system_role_name_mapping
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: system_role_name_mapping
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0021
preserved_exact_tokens:
- system_role_name
- developer
- Anthropic
- OpenAI reasoning family
- Gemini CLI
negative_constraints:
- Adapters must not invent local role names outside model capability metadata.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model selection owner while adjacent docs consume the referenced contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Executor_Protocol.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-020 - Compaction Threshold Metadata

```yaml
plan_unit_id: MS-020
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Per-model metadata may set pressure_start_pct, pressure_aggressive_pct, large_block_threshold, and compact-threshold.
  Unknown capability state is represented explicitly instead of guessed.
gui_related: false
gui_classification_reason: The unit covers model metadata used by prompt/runtime systems rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-017
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: compaction_threshold_metadata
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: compaction_threshold_metadata
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0022
preserved_exact_tokens:
- pressure_start_pct = 70
- pressure_aggressive_pct = 85
- large_block_threshold = 1200
- compact-threshold
negative_constraints:
- Unknown threshold or capability state must not be guessed.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model selection owner while adjacent docs consume the referenced contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-021 - Provider Transform And Cache Capability Semantics

```yaml
plan_unit_id: MS-021
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Provider transform handles normalization and option injection. Provider-side cache and native cache marker
  semantics are capability and request metadata, not PM web-content-cache behavior or generic user settings.
gui_related: false
gui_classification_reason: The unit covers provider transform and cache capability semantics rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-017
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: provider_transform_cache_semantics
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: provider_transform_cache_semantics
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0023
preserved_exact_tokens:
- cache-key
- cache-TTL
- setCacheKey
- /automatic
- cacheControl
- cachePoint
- cachedContent
- metadata.user_id
negative_constraints:
- Provider cache wire fields must not be treated as identical across runtimes.
- Provider-cache controls must not be exposed as general MVP user settings.
compatibility_only_notes:
- cachePoint gap evidence remains a cache_control or cachedContent capability issue.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model selection owner while adjacent docs consume the referenced contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Provider_OpenCode.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-022 - Runtime Specific Request Shaping And API Family Evidence

```yaml
plan_unit_id: MS-022
unit_type: constraint
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Provider-specific request shaping, 1M-context support, reasoning or effort controls, and OpenAI/Azure API-family
  routing are per runtime surface and preserved in capability and request metadata.
gui_related: false
gui_classification_reason: The unit covers provider request shaping and route evidence rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-021
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: runtime_request_shaping_api_family_evidence
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: runtime_request_shaping_api_family_evidence
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0023
preserved_exact_tokens:
- enable_thinking=true
- '#14003'
- '#17494'
- '#14055'
- useCompletionUrls
- responses()
- chat()
- '#15016'
- '#7793'
negative_constraints:
- PM must not hardcode a universal 1M-context signal.
- Non-OpenAI Azure-hosted models must not be forced down the wrong OpenAI API path.
- PM must not assume one universal OpenAI/Azure route.
compatibility_only_notes:
- OpenCode prefers Responses API for OpenAI while Chat-Completions-only proxies have known compatibility issues.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model selection owner while adjacent docs consume the referenced contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Provider_OpenCode.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-023 - Availability Lifecycle And Finish Reason Handling

```yaml
plan_unit_id: MS-023
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Model availability requires registered, authenticated, reachable, and compatible runtime surface. Lifecycle
  state controls dispatch eligibility, and finish_reason stop is insufficient when tool calls require continuation.
gui_related: false
gui_classification_reason: The unit covers runtime dispatch eligibility and tool-loop control flow rather than direct GUI
  presentation.
split_recommended: false
depends_on:
- MS-015
- MS-017
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Model availability requires the model to be registered, authenticated, reachable and on a compatible runtime surface."
- "The runtime lifecycle states are active, deprecated, sunset_pending, sunset and removed, and the lifecycle state controls dispatch eligibility."
- "finish_reason stop alone is not accepted as final completion evidence when tool calls require continuation."
- "With no explicit compatibility policy in force, a model whose state is sunset or removed admits no new dispatch, and a candidate is dispatchable only when its own state allows it and its provider state is healthy or degraded."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: availability_lifecycle_finish_reason_handling
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: availability_lifecycle_finish_reason_handling
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0024
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0025
preserved_exact_tokens:
- active | deprecated | sunset_pending | sunset | removed
- deprecation_notice_ref?
- sunset_at_utc?
- finish_reason = stop
- /control-flow
- '#14972'
negative_constraints:
- finish_reason stop alone cannot be treated as final completion evidence when tool calls require continuation.
compatibility_only_notes:
- Deprecated, sunset, and removed lifecycle states retain only the allowed history and compatibility behavior.
stale_retired_dispositions:
- Model lifecycle state text remains stale/retired-sensitive for deprecated, sunset, and removed dispatch eligibility.
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model selection owner while adjacent docs consume the referenced contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Run_Modes.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-024 - Pricing Metadata Versioning

```yaml
plan_unit_id: MS-024
unit_type: pricing_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Pricing metadata is versioned by pricing_version; user-supplied overrides apply before stale-pricing warnings,
  and Doctor warns when stored pricing metadata is stale relative to the current provider metadata snapshot.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: pricing_metadata_versioning
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: pricing_metadata_versioning
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0026
preserved_exact_tokens:
- pricing_version
- user-supplied overrides
- Doctor integration
- stale relative to the current provider metadata snapshot
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- Pricing metadata and stale-pricing behavior remain explicit; stale warnings must use the provider metadata snapshot.
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/usage-feature.md, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-025 - Billing Entity Cost Attribution

```yaml
plan_unit_id: MS-025
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Cost attribution is keyed by model_id, provider_id, and billing_entity when quota semantics depend on billing
  entity; billing_entity remains canonical even when persisted records expose billing_entity_id or aliases. The key
  is (model_id, provider_id, billing_entity) with string model and provider IDs and the optional string billing entity
  specified in Models §3.3.1.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-024
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: billing_entity_cost_attribution
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: billing_entity_cost_attribution
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0026
preserved_exact_tokens:
- (model_id, provider_id, billing_entity)
- billing_entity_id
- billing_entity
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Models_System.md owns the cost attribution dimension; usage and contracts consume the pricing identity.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/usage-feature.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-026 - Free Tier Billing Provenance Display

```yaml
plan_unit_id: MS-026
unit_type: display_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Free-tier rows display zero-cost pricing with a billing_source label so cost displays preserve provider/runtime
  billing provenance instead of flattening it.
gui_related: true
gui_classification_reason: The unit covers user-visible model selection, display, settings, inspector, or usage presentation
  behavior.
split_recommended: false
depends_on:
- MS-025
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: free_tier_billing_provenance_display
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: free_tier_billing_provenance_display
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0026
preserved_exact_tokens:
- $0
- billing_source
- cost displays
- provider/runtime billing provenance
negative_constraints:
- Cost displays must not flatten provider/runtime billing provenance.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/usage-feature.md, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-027 - OpenCode Reference Pricing Formula

```yaml
plan_unit_id: MS-027
unit_type: reference_formula
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: OpenCode product pricing is a reference formula only, not an authoritative PM cost source; baseline explanations
  may cite getUsage and the normalized token bucket formula while preserving provider caveats.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-024
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: opencode_reference_pricing_formula
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: opencode_reference_pricing_formula
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0026
preserved_exact_tokens:
- OpenCode product pricing is a reference formula
- not an authoritative PM cost source
- packages/opencode/src/session/index.ts:getUsage
- /opencode/src/session/index.ts:getUsage
- /input
- /output/reasoning/cache
- input_rate
- output_rate
- cache_read_rate
- cache_write_rate
- over-200k
- OpenRouter
negative_constraints: []
compatibility_only_notes:
- OpenCode pricing references are explanatory baseline evidence, not PM cost authority.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/usage-feature.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-028 - Provider Sensitive Token Counting

```yaml
plan_unit_id: MS-028
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Provider-sensitive token counting uses token_counting_adapter_id, token_counting_basis, and
  counting_semantics before cost or budget enforcement reads UF-085 token buckets; raw provider counts may be retained
  for audit, while legacy input_tokens/output_tokens/cache_read_input_tokens/cache_creation_input_tokens/reasoning_tokens
  are compatibility aliases only. token_counting_adapter_id is a string adapter identifier and token_counting_basis is
  a string describing the source or basis of the count. counting_semantics uses the UF-085 usage_event shape in
  Plans/dt_event_contracts.schema.json with boolean cache_is_input_subset and reasoning_is_output_subset. The closed
  usage_event payload (pm.event_payload.usage_event.v1) has no field for token_counting_adapter_id or
  token_counting_basis, although Plans/Contracts_V0.md asks to preserve them when provider semantics differ. Their
  event representation is a required governed successor payload edition, pm.event_payload.usage_event.v2 (not yet registered), which carries both
  as strings beside the v1 fields and keeps every v1 field, value and digest unchanged for historical records. The
  successor edition is its own event-authority schema task under DL-045; this unit does not hand-widen the closed v1
  payload and authors no v2 schema.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-025
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Before cost or budget enforcement reads the normalized token buckets, provider-sensitive counting uses token_counting_adapter_id, token_counting_basis and counting_semantics. Cache or reasoning counts declared subsets are not added again to the inclusive totals."
- "A legacy input_tokens, output_tokens, cache_read_input_tokens, cache_creation_input_tokens or reasoning_tokens value is read as a compatibility alias only and never as a model-row canonical usage field."
- "A historical closed usage_event v1 payload contains neither token_counting_adapter_id nor token_counting_basis."
- "The successor specification for pm.event_payload.usage_event.v2 calls for two string fields, token_counting_adapter_id and token_counting_basis. Historical v1 records retain their original fields, values and digests."
- "The unregistered pm.event_payload.usage_event.v2 successor cannot serve as an active usage event edition. The current v1 payload remains closed to its existing fields."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: provider_sensitive_token_counting
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: provider_sensitive_token_counting
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0026
preserved_exact_tokens:
- token_counting_adapter_id
- token_counting_basis
- input_tokens
- output_tokens
- cache_read_input_tokens
- cache_creation_input_tokens
- reasoning_tokens
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Provider raw counts may be preserved for audit, but adapter results feed canonical UF-085 cost and budget token buckets.
- Legacy token names must not become model-row canonical usage fields.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/usage-feature.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-029 - Context Breakdown Usage View

```yaml
plan_unit_id: MS-029
unit_type: gui_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Thread context details consume canonical model/runtime usage metadata for basic
  capacity/effective-window, token/cost, effective model facts and useful compaction status.
  Role/tool/source composition and grouped source breakdowns stay internal for
  enforcement/debugging; no user-facing Breakdown/Curated/Raw source-inspection view or per-run
  inclusion receipt is required.
gui_related: true
gui_classification_reason: The unit covers user-visible model selection, display, settings, inspector, or usage presentation
  behavior.
split_recommended: false
depends_on:
- MS-028
unblocks: []
acceptance_criteria:
  - "Covered source spans remain losslessly available for exact-text audit."
  - "The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage."
  - "Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
  - "Thread context details retain capacity/cost/effective-model facts and useful compaction status without role/tool/source composition, raw/curated source inspection or per-run inclusion receipts."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: context_breakdown_usage_view
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: context_breakdown_usage_view
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0026
- "DL-475; settings batch 2 round r2 complete context-inspection sweep, 2026-11-12"
preserved_exact_tokens:
- Context-detail
- Breakdown
- context usage bar
- token buckets
- role
- tools
- provider/model
negative_constraints:
  - "Do not restore user-facing context source inspection or per-run inclusion receipts through a legacy title, preserved token, shared projection or saved view state."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/usage-feature.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-030 - Bedrock Region Prefix Lookup

```yaml
plan_unit_id: MS-030
unit_type: provider_compatibility
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Bedrock region-prefix mapping uses an explicit lookup table, not string slicing; PM may add required regional
  prefixes only through the table and must honor no-rewrite exemptions for ARNs and provider-native canonical IDs.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: bedrock_region_prefix_lookup
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: bedrock_region_prefix_lookup
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0027
preserved_exact_tokens:
- Region-prefix mapping MUST use an explicit lookup table
- rather than string slicing
- /model-id
- ARNs
- provider-native ids
- us
- eu
- ap
- sa
- unknown/new region
negative_constraints:
- Unknown or new Bedrock regions receive no implicit prefix and require an explicit mapping update.
compatibility_only_notes:
- Bedrock region and model-id rewrite rules are deterministic provider-runtime compatibility facts.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Architecture_Invariants.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-031 - Two Gemini Providers Structural Anchor

```yaml
plan_unit_id: MS-031
unit_type: structural_anchor
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: The Two Gemini providers heading and alias remain preserved as a structural anchor; no product body text is
  introduced by this span.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: two_gemini_providers_structural_anchor
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: two_gemini_providers_structural_anchor
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0028
preserved_exact_tokens:
- 4.4 Two Gemini providers
- 4.4-two-gemini-providers
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- This is a structural anchor disposition only.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-032 - Web Capability Mirror And Site Reader Routing

```yaml
plan_unit_id: MS-032
unit_type: consumer_alignment
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Models_System mirrors web provider capability routing from the PM WebProviderAdapterRegistry while preserving
  Site Reader as the default and primary path and keeping Firecrawl, Tavily, Exa, Anthropic/OpenAI model-native search,
  Google-compatible adapters, DuckDuckGo, MCP projections, and coding-agent bridge routes as explicit fallback, alternative,
  or override routes with credential refs, support tier, health, cost/cache, egress policy, and projection state rather than
  raw secrets or competing provider truth.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- Model/provider catalog rows that expose web capability mirror registry adapter IDs, operation support, model-native availability, and projection state; they do not create a separate web provider dependency graph.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: web_capability_mirror_site_reader_routing
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: web_capability_mirror_site_reader_routing
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0029
preserved_exact_tokens:
- This consumer-capability section mirrors the linked owner contract
- Site Reader is the DEFAULT and PRIMARY webfetch routing path
- Firecrawl
- Tavily
- Exa
- Anthropic/OpenAI model-native search
- Google-compatible adapters
- DuckDuckGo
- WebProviderAdapterRegistry
- fallback/alternative paths
negative_constraints:
- Firecrawl, Tavily, and Exa webfetch capability must not be flattened to fallback-only merely because Site Reader is preferred.
- Do not make provider/model catalog rows the source of truth for web adapter capability, secrets, egress policy, or MCP projection state.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- This section mirrors linked owner contracts and stays aligned without owning payload validation.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-033 - Model Native Websearch Classification

```yaml
plan_unit_id: MS-033
unit_type: provider_taxonomy
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: 'Web capability disclosure preserves the two-class provider model: Anthropic and OpenAI websearch are native/model-native,
  while backend/API and PM-composed routes remain distinct.'
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-032
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: model_native_websearch_classification
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: model_native_websearch_classification
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0029
preserved_exact_tokens:
- native (model)
- model-native
- pm-composed
- backend/API
- two-class provider model
negative_constraints:
- Anthropic and OpenAI websearch support must not be relabeled as pm-composed.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-034 - DuckDuckGo And Google Adapter Semantics

```yaml
plan_unit_id: MS-034
unit_type: provider_compatibility
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: DuckDuckGo/DDG remains enabled-by-default best-effort no-key fallback with native-ish search and PM-composed
  or partial fetch/extract/crawl semantics; Google remains a pluggable adapter slot with display label Google.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-032
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: duckduckgo_google_adapter_semantics
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: duckduckgo_google_adapter_semantics
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0029
preserved_exact_tokens:
- DuckDuckGo
- DDG
- enabled-by-default
- /no-key
- native-ish
- partial crawl
- Google
- display label `Google`
- pluggable adapter slot
negative_constraints:
- DuckDuckGo partial crawl behavior must not disappear.
- Google ledger support semantics must not be collapsed away.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-035 - Firecrawl Identity And Config Registry

```yaml
plan_unit_id: MS-035
unit_type: provider_config
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Firecrawl provider identity preserves provider ID firecrawl, display name Firecrawl, priority below Exa and
  Tavily and above DDG, default-disabled state until API key or self-hosted URL, and base configuration fields.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-032
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: firecrawl_identity_config_registry
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: firecrawl_identity_config_registry
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0029
preserved_exact_tokens:
- proxy_mode
- basic
- enhanced
- auto
- Fire Engine
- enabled
- api_key
- base_url
- timeout_ms
- cache_enabled
- firecrawl
- Firecrawl
- below Exa, Tavily; above DDG
- disabled (requires API key or self-hosted URL)
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- Retire exact stale residue "stale cited-search framing and older `newtools` wording" from owner/provider canon.
owner_boundary_notes:
- The Firecrawl owner section preserves base configuration fields and default-disabled state.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-036 - Firecrawl Deployment Disclosure Boundary

```yaml
plan_unit_id: MS-036
unit_type: gui_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: PM must disclose deployment mode, requested/effective adapter identity, and capability differences before
  fallback or recovery and must not silently switch between self-hosted Firecrawl and hosted/cloud Firecrawl.
gui_related: true
gui_classification_reason: The unit covers user-visible model selection, display, settings, inspector, or usage presentation
  behavior.
split_recommended: false
depends_on:
- MS-035
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Before a fallback or recovery, PM discloses the deployment mode, the requested/effective adapter identity and the capability differences."
- "PM never silently switches between self-hosted Firecrawl and hosted/cloud Firecrawl."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: firecrawl_deployment_disclosure_boundary
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: firecrawl_deployment_disclosure_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0029
preserved_exact_tokens:
- self-hosted Firecrawl
- hosted/cloud Firecrawl
- deployment mode
- requested/effective adapter identity
- fallback or recovery
negative_constraints:
- PM MUST NOT silently switch between self-hosted Firecrawl and hosted/cloud Firecrawl.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-037 - Tavily Heavy Mode Non Default Policy

```yaml
plan_unit_id: MS-037
unit_type: runtime_policy
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Tavily heavy-mode settings are reserved for precision needs, fallback scenarios, or explicit user requests;
  default runtime behavior uses lighter modes and PM search-then-read depth handling.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-032
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: tavily_heavy_mode_non_default_policy
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: tavily_heavy_mode_non_default_policy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0029
preserved_exact_tokens:
- 'search_depth: "advanced"'
- 'include_raw_content: true'
- chunks_per_source
- 'search_depth: "basic"'
- 'search_depth: "fast"'
- precision needs
- fallback scenarios
- explicit user request
negative_constraints:
- Tavily heavy-mode settings are never defaults.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-038 - Web Operation Input Surface Mirror

```yaml
plan_unit_id: MS-038
unit_type: schema_mirror
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: 'Models_System mirrors web-operation inputs and capability surfaces without owning payload validation: websearch
  sources/categories, webfetch pdf_mode, webextract JSON Schema limits, and webfetch/webcrawl diff status remain explicit.'
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-032
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: web_operation_input_surface_mirror
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: web_operation_input_surface_mirror
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0029
preserved_exact_tokens:
- websearch
- sources
- categories
- webfetch
- 'pdf_mode: fast|auto|ocr'
- webextract
- JSON Schema draft-07
- schema
- 50KB maximum
- no external `$id` references
- webcrawl
- diff status
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Models_System mirrors input/capability surface; payload validation remains with the linked tool/owner contracts.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-039 - Webresearch Tiering And Automation Session Boundary

```yaml
plan_unit_id: MS-039
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: webresearch defaults autonomous to false and exposes PM-composed default, enhanced PM recipe, and provider-native
  agent tiers; research automation_session follows browser capability and permission models.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-032
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "webresearch defaults autonomous to false, so a research session that was not configured to be autonomous does not run autonomously."
- "webresearch exposes three tiers: the PM-composed default, the enhanced PM recipe and the provider-native agent."
- "A research automation_session follows the browser capability and permission models rather than defining its own."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: webresearch_tiering_automation_session_boundary
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: webresearch_tiering_automation_session_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0029
preserved_exact_tokens:
- webresearch
- autonomous
- 'false'
- PM-composed default
- enhanced PM recipe
- provider-native agent
- automation_session
- three-tier permission model
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-040 - Persona Runtime Preference Schema

```yaml
plan_unit_id: MS-040
unit_type: schema_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Personas may carry temperature, top_p and other capability-filtered answer controls, but no
  provider/model/variant/effort default. Old PERSONA.md default_platform, default_model, default_variant
  and reasoning_effort are compatibility-read only; disclose their retirement, preserve source bytes for
  inspection and omit them from new writes. See Personas §3.2.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A Persona may carry temperature, top_p and other capability-filtered answer controls but no provider, model, variant or effort default."
- "An old PERSONA.md default_platform, default_model, default_variant or reasoning_effort is compatibility-read only, and a new write omits it."
- "The retirement of those defaults is disclosed and their source bytes are preserved for inspection."
- "Answer controls are capability-filtered to the model in use."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: persona_runtime_preference_schema
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: persona_runtime_preference_schema
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0030
preserved_exact_tokens:
- PERSONA-MODEL-OVERRIDES
- rust-engineer
- anthropic/claude-sonnet-4
- powerful
- 'temperature: 0.2'
- 'top_p: null'
- 'reasoning_effort: "high"'
- default_platform
- default_model
- default_variant
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Personas.md#PERSONA-SCHEMA, PolicyRule:Decision_Policy.md§2, ContractName:Plans/Prompt_Pipeline.md#PROVIDER-CAPABILITY-FILTERING'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-041 - Persona Preference Priority And Fallback

```yaml
plan_unit_id: MS-041
unit_type: selection_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Persona preference no longer supplies a model selection source. Old preferred
  platform/model/variant/effort fields are inert compatibility reads and never preselect or block a
  model; use the fixed §2 normal defaults. Answer-control filtering still records requested/effective
  outcomes.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-040
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: persona_preference_priority_fallback
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: persona_preference_priority_fallback
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0030
preserved_exact_tokens:
- priority 2
- priority 1
- logs a warning
- falls through to the next priority level
- run is NOT blocked
negative_constraints:
- Unavailable retired Persona fields must not block the run or silently become shared defaults.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Personas.md#PERSONA-SCHEMA, PolicyRule:Decision_Policy.md§2, ContractName:Plans/Prompt_Pipeline.md#PROVIDER-CAPABILITY-FILTERING'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-042 - Unsupported Runtime Controls Skipped State

```yaml
plan_unit_id: MS-042
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Unsupported Persona runtime controls such as temperature or top_p are recorded as skipped
  and excluded from effective runtime state instead of silently ignored.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-040
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: unsupported_runtime_controls_skipped_state
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: unsupported_runtime_controls_skipped_state
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0030
preserved_exact_tokens:
- temperature
- top_p
- reasoning_effort
- recorded as skipped
- excluded from the effective runtime state
- silently ignored
negative_constraints:
- Unsupported runtime controls must not be silently ignored.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Personas.md#PERSONA-SCHEMA, PolicyRule:Decision_Policy.md§2, ContractName:Plans/Prompt_Pipeline.md#PROVIDER-CAPABILITY-FILTERING'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-043 - Variants Section Anchor

```yaml
plan_unit_id: MS-043
unit_type: structural_anchor
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: The Variants section and VARIANTS anchor are preserved as the owner location for named model presets and related
  variant behavior.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: variants_section_anchor
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: variants_section_anchor
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0031
preserved_exact_tokens:
- VARIANTS
- 6. Variants system
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- This structural PlanUnit preserves the section anchor that subsequent variant units elaborate.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-044 - Variant Definition

```yaml
plan_unit_id: MS-044
unit_type: variant_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: A Variant is a named model preset that users can quickly switch between to cycle through models without editing
  config.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-043
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: variant_definition
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: variant_definition
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0032
preserved_exact_tokens:
- Variant
- named model preset
- quickly switch
- cycle through models
- without editing config
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-045 - Built In Variant Resolution

```yaml
plan_unit_id: MS-045
unit_type: variant_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Built-in variants default, fast, and powerful resolve dynamically from available providers; unavailable
  target models fall back to default. Smallest/cheapest available model means allowed and runnable now;
  missing small routes fall back with disclosure. Teach also enforces MS-117 on every resolution,
  including no-small-model cases, and naming freezes its resolved request without silent substitution.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-044
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: built_in_variant_resolution
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: built_in_variant_resolution
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0033
preserved_exact_tokens:
- default
- fast
- powerful
- Smallest/cheapest available model
- Largest/most capable available model
- resolved dynamically
- falls back to the `default` variant
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-046 - Custom Variant Config Schema

```yaml
plan_unit_id: MS-046
unit_type: schema_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Custom variants are defined in config with unique validated names, canonical model IDs, optional
  effort, and optional descriptions capped at 200 characters. The shared model/depth picker stores
  its route-supported depth choice as effort. Older entries without effort carry no explicit depth request.
  The picker applies WL4 B validation: test a new typed exact name with one small call before save, never save a refused or
  unreachable name, and infer no capabilities from acceptance. Existing imported/unavailable presets can
  be read with a warning and disclosed runtime fallback; a warning alone does not permit a new
  unvalidated model save.
gui_related: true
gui_classification_reason: >-
  Defines the preset editor model/depth picker and save refusal for unvalidated typed model names.
split_recommended: false
depends_on:
- MS-044
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A new typed exact model name is saved only after one small call tests it, and a refused or unreachable name is never saved."
- "Acceptance of a model name infers no capability from that acceptance."
- "A custom variant carries a unique validated name, a canonical model ID and an optional description capped at 200 characters."
- "An existing imported or unavailable preset stays readable with a warning and a disclosed runtime fallback, and that warning alone does not permit a new unvalidated model save."
- "The shared model/depth picker saves its selected route-supported depth as effort in the custom variant. Reading an older variant without effort supplies no explicit depth request."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: custom_variant_config_schema
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: custom_variant_config_schema
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0034
preserved_exact_tokens:
- '[[variants]]'
- my-variant
- cheap
- anthropic/claude-sonnet-4
- openai/gpt-5-mini
- ^[a-z][a-z0-9-]{0,30}[a-z0-9]$
- Max 200 characters
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-047 - Disabled Variants Visibility

```yaml
plan_unit_id: MS-047
unit_type: gui_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Built-in and custom variants can be disabled through variants_disabled entries; disabled variants do not appear
  in the model picker or variant cycling UI.
gui_related: true
gui_classification_reason: The unit covers user-visible model selection, display, settings, inspector, or usage presentation
  behavior.
split_recommended: false
depends_on:
- MS-043
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: disabled_variants_visibility
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: disabled_variants_visibility
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0035
preserved_exact_tokens:
- '[variants_disabled]'
- '"fast" = true'
- Disabled variants
- model picker
- variant cycling UI
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-048 - Variant Cycling Surfaces

```yaml
plan_unit_id: MS-048
unit_type: gui_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Users can cycle enabled variants through a configurable keybind, the Chat panel model picker dropdown, and
  the command palette.
gui_related: true
gui_classification_reason: The unit covers user-visible model selection, display, settings, inspector, or usage presentation
  behavior.
split_recommended: false
depends_on:
- MS-043
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: variant_cycling_surfaces
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: variant_cycling_surfaces
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0036
preserved_exact_tokens:
- keybind
- configurable
- default unbound
- model picker dropdown
- Chat panel
- command palette
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-049 - Active Variant Priority And Persistence

```yaml
plan_unit_id: MS-049
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Selecting or cycling to a variant selects its model and any saved effort as a priority-1 run/session
  choice. The existing effort policy resolves requested effort against the effective route. The choice remains
  local to that session; config.default_variant and ai.models.default-variant are retired compatibility
  inputs and never create a persistent default. Presets stay selectable through the picker, configurable
  preset key and command palette.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-048
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: active_variant_priority_persistence
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: active_variant_priority_persistence
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0036
preserved_exact_tokens:
- priority 3
- subsequent runs
- persisted per session
- not across restarts
- config.default_variant
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-050 - Persona Default Variant Schema

```yaml
plan_unit_id: MS-050
unit_type: schema_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Per-Persona default_variant is retired: compatibility-read old fields as inert source data, disclose
  removal, and omit from new Persona writes. Presets remain model picker shortcuts, not Persona-owned
  model defaults.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-040
- MS-043
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: persona_default_variant_schema
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: persona_default_variant_schema
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0037
preserved_exact_tokens:
- default_variant
- PERSONA.md frontmatter
- 'default_variant: "powerful"'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Personas.md#PERSONA-SCHEMA'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-051 - Persona Variant Preselection

```yaml
plan_unit_id: MS-051
unit_type: gui_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Activating a Persona never preselects a model or variant. Old default_variant values are inert
  compatibility data. A person may still select or cycle presets as explicit run/session model choices.
gui_related: true
gui_classification_reason: The unit covers user-visible model selection, display, settings, inspector, or usage presentation
  behavior.
split_recommended: false
depends_on:
- MS-050
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: persona_variant_preselection
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: persona_variant_preselection
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0037
preserved_exact_tokens:
- pre-selected
- Persona is active
- user can still cycle
- during the session
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Personas.md#PERSONA-SCHEMA'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-052 - Model Alias Resolution

```yaml
plan_unit_id: MS-052
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Model aliases are optional friendly names that resolve to canonical provider_id/model_id identifiers for model
  override parsing; keys normalize lowercase and spaces/underscores/hyphens, and resolution order is alias, exact model id,
  exact display name. A person's own nicknames live in one Settings list, Model nicknames (ai.models.model-alias), whose
  rules MS-053 owns (DL-479).
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-012
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: model_alias_resolution
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: model_alias_resolution
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0038
preserved_exact_tokens:
- provider_id/model_id
- model_override
- lowercasing
- spaces/underscores/hyphens
- alias → exact model id → exact display name
- model-unavailable
- aliases are lookup keys
- variants are named model presets
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-053 - Canonical Media Alias Registry

```yaml
plan_unit_id: MS-053
unit_type: alias_registry
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: |-
  The default media alias registry includes canonical image, video, and TTS aliases that resolve per the alias normalization rules and may be extended or overridden by users.
  DL-479: users MAY add or override aliases in the one Model nicknames list, ai.models.model-alias, on Settings › Models › Presets and nicknames, for chat and media models; Media has no nickname setting of its own. A line is a nickname and its canonical provider_id/model_id, with no depth (presets hold depth), chosen with the shared chat model picker as an overlay; an exact typed name passes one small call before saving. The built-ins are listed in the same list, marked built in; a line whose normalized nickname matches one replaces it for lookup, and removing that line brings it back. The stored value holds only the person's own lines, default {}. A second nickname that normalizes the same as one already at that level, or one equal to an exact model id, is refused with the reason. A nickname never proves availability. Everywhere is home with optional This project lines and no Computer or Device value; each nickname resolves on its own, so a project's line wins for that nickname and Everywhere-only nicknames still apply in the project. The retired media.image.model-aliases box is a compatibility read: own entries merge at the same level; an entry drops only when its normalized nickname and resolved canonical model both equal a shipped built-in pair (the same nickname with another model is the person's override and merges, and an unresolvable model is listed for review); a Computer-level entry is shown once for review and never applied silently, and on a clash the Model nicknames entry is kept and the other listed.
gui_related: true
gui_classification_reason: The unit covers user-visible model selection, display, settings, inspector, or usage presentation
  behavior.
split_recommended: false
depends_on:
- MS-052
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: canonical_media_alias_registry
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: canonical_media_alias_registry
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0039
- pldg-20260624-001-provider-updates:atom-0141
- DL-479; Jared 2026-11-13, one nickname list (settings feedback item 4)
preserved_exact_tokens:
- MEDIA-ALIASES
- nano banana
- nano banana pro
- veo fast
- tts flash
- tts pro
- gemini-2.5-flash-image
- gemini-3-pro-image-preview
- veo-3.1-fast-generate-preview
- gemini-2.5-flash-preview-tts
- gemini-2.5-pro-preview-tts
- default alias registry
- users MAY add or override aliases
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Media_Generation_and_Capabilities.md#MEDIA-GENERATE, PolicyRule:Decision_Policy.md§2'
- 'ContractRef: ContractName:Plans/Media_Generation_and_Capabilities.md#MEDIA-GENERATE, PolicyRule:Decision_Policy.md§2'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-054 - GUI Model Label ID Separation

```yaml
plan_unit_id: MS-054
unit_type: gui_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Model selection surfaces distinguish human-friendly labels from canonical stored IDs and remain views over
  the model contract.
gui_related: true
gui_classification_reason: The unit covers user-visible model selection, display, settings, inspector, or usage presentation
  behavior.
split_recommended: false
depends_on:
- MS-012
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_model_label_id_separation
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: gui_model_label_id_separation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0040
preserved_exact_tokens:
- GUI-MODELS
- human-friendly labels
- canonical stored ids
- Model selection surfaces
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/DRY_Rules.md, ContractName:Plans/Prompt_Pipeline.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-055 - Chat Model Picker Display Contract

```yaml
plan_unit_id: MS-055
unit_type: gui_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  The Chat panel model picker displays cleaned primary labels, runtime-platform secondary labels when
  needed, capability indicators, and the exact raw canonical model ID in the detailed inspector. Reuse
  this picker as a floating overlay in every model row, with depth inside the same picker. Permit an
  exact name only after one small service/account call accepts it; refusal or unreachable service saves
  nothing. That success proves no capability, and unknown vision/effort/tool features stay unknown until
  proven.
gui_related: true
gui_classification_reason: The unit covers user-visible model selection, display, settings, inspector, or usage presentation
  behavior.
split_recommended: false
depends_on:
- MS-054
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "The Chat panel model picker shows cleaned primary labels, runtime-platform secondary labels where needed and capability indicators, with the exact raw canonical model ID in the detailed inspector."
- "A typed exact name is permitted only after one small service/account call accepts it; a refusal or an unreachable service saves nothing."
- "That acceptance proves no capability: unknown vision, effort or tool features stay unknown until proven."
- "The picker is reused as a floating overlay in every model row, with depth inside the same picker."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: chat_model_picker_display_contract
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: chat_model_picker_display_contract
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0041
preserved_exact_tokens:
- primary label
- cleaned model name
- secondary label
- runtime platform
- capability indicators
- exact raw canonical model id
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/usage-feature.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-056 - Picker Selection Requested Override

```yaml
plan_unit_id: MS-056
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Selecting a model in the picker creates a priority-1 requested override and duplicate runtime surfaces
  for the same canonical ID are disambiguated with concrete runtime surface state. A Settings picker
  writes only its declared default scope as one model/depth value. A typed name uses the same requested-
  model pipeline only after WL4 B validation; failed validation preserves the previous saved value.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-055
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Selecting a model inside a run creates a priority-1 requested override for that run."
- "Two runtime surfaces of the same canonical model ID are disambiguated by their concrete runtime surface state."
- "A typed name enters the requested-model pipeline only after WL4 B validation, and a failed validation keeps the previous saved value."
- "A Settings picker writes only its declared default scope, as one model/depth value."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: picker_selection_requested_override
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: picker_selection_requested_override
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0041
preserved_exact_tokens:
- selecting a model
- priority-1 requested override
- two runtime surfaces
- same canonical model id
- concrete runtime surface
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/usage-feature.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-057 - Settings Models Availability Display

```yaml
plan_unit_id: MS-057
unit_type: gui_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Settings > Models shows provider/runtime grouping, concrete runtime surface availability, current
  defaults and sources, supported image-generation model/route rows, and stale/silent/partial discovery
  state without inferring unsupported when discovery is silent or stale. Image-generation support in
  Settings is route-specific rather than Gemini-primary: OpenAI API-key `gpt-image-2`, Responses
  `image_generation`, mandatory OpenAI/Codex subscription-backed image generation, MiniMax `image-01`,
  Antigravity OAuth/internal `gemini-3.1-flash-image`, Gemini Direct where verified, and
  disabled/capability-gated/unverified provider rows are displayed separately from broader text-only
  public `agy` capability rows. One Default models list offers Everywhere and This project only, showing
  the named fallback source and its current model/depth. §7.2 owns all rows, including the six jobs,
  naming, Teach, BSD and per-kind media routes. Depth is chosen inside the model picker, with no separate
  helper/model/depth setting. Presets and nicknames remain below, the nicknames as the one Model nicknames
  list for chat and media models (DL-479), More options links What actually ran to run history, and Service
  tried first moves to Limits & switching.
gui_related: true
gui_classification_reason: The unit covers user-visible model selection, display, settings, inspector, or usage presentation
  behavior.
split_recommended: false
depends_on:
- MS-054
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- Settings image-generation rows are not left Gemini-primary after provider-update ledger compilation.
- Public text-only `agy` rows are visible as capability rows but not selectable image-generation engines.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: settings_models_availability_display
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: settings_models_availability_display
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0042
- pldg-20260624-001-provider-updates:atom-0144
preserved_exact_tokens:
- Settings > Models
- settings for what image generation models are supported
- They were primarily Gemini models before
- ChatGPT
- agy models(The ones that actually support media generation)
- gpt-image-2
- image_generation
- OpenAI/Codex subscription-backed image generation
- gemini-3.1-flash-image
- image-01
- disabled
- capability-gated
- unverified
- provider/runtime grouping
- concrete runtime surface availability
- current defaults and their source
- availability or capability gaps
- silent or stale
- model discovery `/state`
- stale cached models
- partial or complete
negative_constraints:
- Do not leave GUI or Settings supported image-generation model sections Gemini-primary after compiling provider updates.
- Do not add public text-only `agy` rows to the image-generation engine picker as if they generate images.
- Do not collapse OpenAI API-key `gpt-image-2`, Responses `image_generation`, and OpenAI/Codex subscription-backed image generation into one generic OpenAI row.
- Do not collapse Antigravity public `agy` CLI text/coding rows with the separate OAuth/internal `gemini-3.1-flash-image` generated-image route.
compatibility_only_notes: []
stale_retired_dispositions:
- Stale cached model visibility and silent discovery must be displayed as state, not converted into unsupported claims.
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Provider_OpenCode.md, ContractName:Plans/storage-plan.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-058 - Model Refresh And Threshold Actions

```yaml
plan_unit_id: MS-058
unit_type: gui_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Settings exposes scoped user-triggered Refresh Models and Refresh Providers actions, may refresh automatically
  on connect/reconnect/boot/profile activation, and opens Edit Threshold at the most-local applicable override with default-source
  disclosure.
gui_related: true
gui_classification_reason: The unit covers user-visible model selection, display, settings, inspector, or usage presentation
  behavior.
split_recommended: false
depends_on:
- MS-057
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: model_refresh_threshold_actions
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: model_refresh_threshold_actions
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0042
preserved_exact_tokens:
- Refresh Models
- Refresh Providers
- initial connect
- reconnect
- app boot/profile activation
- Edit Threshold
- most-local applicable override
- provider default
- model default
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Provider_OpenCode.md, ContractName:Plans/storage-plan.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-059 - Runtime Qualified Effort Capability

```yaml
plan_unit_id: MS-059
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Variant and effort controls remain runtime-qualified capability data; effort support is not inferred from
  model-name similarity, and provider features may expose provider-specific thinking controls rather than a universal effort
  enum.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-017
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: runtime_qualified_effort_capability
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: runtime_qualified_effort_capability
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0043
preserved_exact_tokens:
- effort support
- model-name similarity
- /features
- thinkingLevel
- thinkingBudget
- Gemini CLI
- Gemini 3-style
- 2.5-style
- runtime-qualified capability data
- universal effort enum
negative_constraints:
- Effort support is never inferred solely from model-name similarity.
- PM must not hardcode a universal effort enum for provider-specific thinking controls.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-060 - Effort GUI Requested Effective Disclosure

```yaml
plan_unit_id: MS-060
unit_type: gui_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: The GUI displays unavailable, silent, or stale discovery as Unknown rather than Unsupported and keeps requested
  and effective reasoning/effort selections distinct when runtimes clamp or ignore values.
gui_related: true
gui_classification_reason: The unit covers user-visible model selection, display, settings, inspector, or usage presentation
  behavior.
split_recommended: false
depends_on:
- MS-059
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: effort_gui_requested_effective_disclosure
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: effort_gui_requested_effective_disclosure
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0043
preserved_exact_tokens:
- Unknown
- Unsupported
- requested
- effective
- reasoning/effort
- runtime clamps or ignores
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- Unavailable, silent, or stale discovery should display Unknown instead of asserting Unsupported.
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-061 - Legacy Effort Wording Supersession

```yaml
plan_unit_id: MS-061
unit_type: compatibility_disposition
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Legacy consumer wording that treats Gemini or Cursor effort as universally unsupported is superseded by the
  runtime-qualified capability rule.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-059
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: legacy_effort_wording_supersession
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: legacy_effort_wording_supersession
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0043
preserved_exact_tokens:
- Plans/assistant-chat-design.md
- /assistant-chat-design.md
- Gemini effort
- Cursor effort
- universally unsupported
- superseded
negative_constraints: []
compatibility_only_notes:
- Legacy assistant-chat effort-support wording is compatibility-only and superseded by runtime-qualified capability data.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-062 - Detailed Inspector Runtime Identity

```yaml
plan_unit_id: MS-062
unit_type: gui_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Detailed inspectors show the exact raw canonical model ID, concrete runtime surface, and any effective reroute
  or clamp the provider performed.
gui_related: true
gui_classification_reason: The unit covers user-visible model selection, display, settings, inspector, or usage presentation
  behavior.
split_recommended: false
depends_on:
- MS-054
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: detailed_inspector_runtime_identity
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: detailed_inspector_runtime_identity
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0044
preserved_exact_tokens:
- Detailed inspectors
- exact raw canonical model id
- concrete runtime surface
- effective reroute
- clamp
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/usage-feature.md, ContractName:Plans/storage-plan.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-063 - OpenCode Baseline Deltas Anchor

```yaml
plan_unit_id: MS-063
unit_type: structural_anchor
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: The OpenCode baseline and Puppet Master deltas section anchor is preserved as a reference baseline location.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: opencode_baseline_deltas_anchor
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: opencode_baseline_deltas_anchor
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0045
preserved_exact_tokens:
- BASELINE-DELTAS
- OpenCode baseline and Puppet Master deltas
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-064 - OpenCode Model Baseline

```yaml
plan_unit_id: MS-064
unit_type: baseline_reference
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: OpenCode baseline behavior uses provider_id/model_id parsing, first-slash splitting, config model then model.json
  last-used then internal priority sort, provider options, per-agent overrides, provider transforms, and regex overflow detection.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-063
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: opencode_model_baseline
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: opencode_model_baseline
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0046
preserved_exact_tokens:
- provider_id/model_id
- parseModel()
- first `/`
- config `model` field
- last used (`model.json`)
- internal priority sort
- config.provider.<id>.options
- agent.<name>.model
- regex patterns
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-065 - Puppet Master Non GUI Model Deltas

```yaml
plan_unit_id: MS-065
unit_type: delta_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Puppet Master keeps the OpenCode model identifier format, Rust provider facade normalization and Rust
  auto-compaction integration. Model selection uses the fixed §2 order. config.model_priority, Persona
  default_model and config.default_variant are retired compatibility reads only, never active selection
  controls.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-064
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: puppet_master_non_gui_model_deltas
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: puppet_master_non_gui_model_deltas
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0047
preserved_exact_tokens:
- config.model_priority
- default_model
- PERSONA.md frontmatter
- config.default_variant
- Rust provider facade
- auto-compaction
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/OpenCode_Deep_Extraction.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-066 - Puppet Master GUI Model Deltas

```yaml
plan_unit_id: MS-066
unit_type: gui_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Puppet Master adds the full Chat model/depth picker overlay and the one Default models list in Settings
  beyond the OpenCode TUI baseline. Persona model editing is retired; all rows use shared picker behavior
  with supported effort and WL4 B validation of typed names.
gui_related: true
gui_classification_reason: The unit covers user-visible model selection, display, settings, inspector, or usage presentation
  behavior.
split_recommended: false
depends_on:
- MS-064
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: puppet_master_gui_model_deltas
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: puppet_master_gui_model_deltas
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0047
preserved_exact_tokens:
- GUI model picker
- full model picker dropdown in Chat
- dedicated Models settings tab
- per-Persona override editing
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/OpenCode_Deep_Extraction.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-067 - Acceptance Model Identity And Selection

```yaml
plan_unit_id: MS-067
unit_type: acceptance_criteria
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Acceptance criteria require provider_id/model_id identifiers, parseModel first-slash splitting, and deterministic
  model selection for identical inputs.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-012
- MS-015
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: acceptance_model_identity_selection
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: acceptance_model_identity_selection
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0048
preserved_exact_tokens:
- ACCEPTANCE
- AC-MOD01
- AC-MOD02
- provider_id/model_id
- parseModel()
- split on the first `/` only
- deterministically
- same model MUST be selected
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Models_System.md, ContractName:Plans/Progression_Gates.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-068 - Acceptance Persona Fallback

```yaml
plan_unit_id: MS-068
unit_type: acceptance_criteria
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Persona default_model is compatibility-read only and supplies no model precedence. Retired preferences
  never block a run or bypass the ordinary model resolver; disclose the retirement without mutating
  shared defaults.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-041
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: acceptance_persona_fallback
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: acceptance_persona_fallback
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0048
preserved_exact_tokens:
- AC-MOD03
- AC-MOD04
- Per-Persona `default_model`
- explicit run-envelope
- tier-config model settings
- log a warning
- fall through
- run MUST NOT be blocked
negative_constraints:
- Retired Persona model preferences never select or block a model.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Models_System.md, ContractName:Plans/Progression_Gates.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-069 - Acceptance Variant Resolution And Validation

```yaml
plan_unit_id: MS-069
unit_type: acceptance_criteria
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Built-in variants resolve dynamically and fall back to default with disclosure when unavailable. Custom
  variants validate unique name and canonical model identity, with WL4 B checking a typed exact name
  before any new save; refusal or unreachable service saves nothing. Existing unavailable config entries
  remain inspectable with warnings and runtime fallback, without allowing warning-only saves of new
  names.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-045
- MS-046
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A built-in variant resolves dynamically and falls back to default with disclosure when it is unavailable."
- "A custom variant is validated for a unique name and a canonical model identity, with WL4 B checking the typed exact name before any new save."
- "A refusal or an unreachable service saves nothing."
- "An existing unavailable config entry stays inspectable with warnings and runtime fallback, without allowing a warning-only save of a new name."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: acceptance_variant_resolution_validation
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: acceptance_variant_resolution_validation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0048
preserved_exact_tokens:
- AC-MOD05
- AC-MOD06
- Built-in variants
- resolve dynamically
- fall back to `default`
- Custom variants
- unique name
- valid model identifier
- warning logged
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Models_System.md, ContractName:Plans/Progression_Gates.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-070 - Acceptance Model Picker And Settings UI

```yaml
plan_unit_id: MS-070
unit_type: acceptance_criteria
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Acceptance criteria require the Chat model picker to display available models grouped by provider with variant
  quick-switch and Settings Models to support per-model option editing and variant management.
gui_related: true
gui_classification_reason: The unit covers user-visible model selection, display, settings, inspector, or usage presentation
  behavior.
split_recommended: false
depends_on:
- MS-055
- MS-057
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: acceptance_model_picker_settings_ui
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: acceptance_model_picker_settings_ui
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0048
preserved_exact_tokens:
- AC-MOD07
- AC-MOD08
- Chat panel model picker
- grouped by provider
- variant quick-switch
- Settings Models tab
- per-model option editing
- variant management
- add/edit/disable/remove
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Models_System.md, ContractName:Plans/Progression_Gates.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-071 - Persona Runtime Controls Addendum Header

```yaml
plan_unit_id: MS-071
unit_type: structural_anchor
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: The Persona Runtime Controls and Provider Capability Matrix addendum heading is preserved as the owner location
  for expanded Persona-driven runtime control behavior.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: persona_runtime_controls_addendum_header
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: persona_runtime_controls_addendum_header
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0049
preserved_exact_tokens:
- 10. Persona Runtime Controls and Provider Capability Matrix (2026-03-06)
- Persona-driven runtime control
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-072 - Persona Runtime Request Set

```yaml
plan_unit_id: MS-072
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  A Persona may request temperature, top_p and supported provider-specific answer controls, but no
  platform/provider, model, variant or reasoning_effort default. Those retired selection fields are
  accepted only by compatibility readers and excluded from new writes.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or backend contract
  behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-040
- MS-071
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: persona_runtime_request_set
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: persona_runtime_request_set
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0050
preserved_exact_tokens:
- platform/provider
- model
- variant
- temperature
- top_p
- reasoning_effort
- provider-specific runtime options
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-073 - Provider Capability Matrix Application Gate

```yaml
plan_unit_id: MS-073
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: 'Only surviving non-model Persona controls participate in effective run assembly after the
  provider capability matrix: prompt/response style, permitted sampling controls, tools and permissions. Model/provider/preset/depth
  preferences are retired and cannot be restored by capability support. Resolve run model/depth through Models
  §2 and the shared ACD-438 picker.'
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, storage, provider compatibility, schema, or
  backend contract behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-072
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving
  coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A Persona's tools and permissions take part in effective run assembly, and they are applied only after the provider capability matrix has evaluated them."
- "A temperature or top_p the active provider cannot honor is recorded in skipped_persona_controls with its reason and provider instead of being shown as applied."
- "Model, provider, preset and depth preferences requested by a Persona are retired and cannot be restored by capability support; the run's model and depth resolve through the canonical model source order and the shared picker."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: provider_capability_matrix_application_gate
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: provider_capability_matrix_application_gate
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0050
- DL-476; settings batch3 fix round r1, 2026-11-12
preserved_exact_tokens:
- effective run assembly
- MUST pass through a provider capability matrix
- before being applied
negative_constraints:
- Persona runtime controls must not be applied before provider capability matrix evaluation.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces
  were split where safe.
```
### MS-074 - Effective Selection Identity Fields

```yaml
plan_unit_id: MS-074
unit_type: data_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Effective model/runtime selection is part of the shared requested/effective identity contract and preserves
  distinct requested/effective platform, model, variant, auth, account, runtime, execution role, and selection reason fields.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, provider compatibility, data contracts, or backend execution
  semantics rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "When the runtime reroutes to another effective model or variant, the run keeps the requested selection it was given and records the reroute as runtime evidence rather than rewriting the requested value."
- "Two accounts on the same provider are not interchangeable for selection or history: a record resolved against one account is not read as the other account's run."
- "Model selection does not collapse provider and account identity, execution role and operational identity into one field."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: effective_selection_identity_fields
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: effective_selection_identity_fields
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0051
preserved_exact_tokens:
- requested_platform
- effective_platform
- requested_model
- effective_model
- model_id_raw
- requested_variant
- effective_variant
- effort
- requested_auth_mode
- effective_auth_mode
- auth_family
- compact_threshold
- pool_scope
- effective_runtime
- effective_runtime_snapshot
- requested_account_policy
- requested_account_id?
- requested_account_binding?
- effective_account_id?
- effective_provider_identity?
- account_switch_reason?
- execution_role
- selection_reason
negative_constraints:
- Model selection must not collapse provider/account identity, execution role, and operational identity into one field.
- Same-provider accounts are not interchangeable for selection or history purposes.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Support and disclosure must show whether a requested control was honored, skipped, or clamped.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Multi-Account.md, ContractName:Plans/Contracts_V0.md'
- 'ContractRef: ContractName:Plans/Decision_Policy.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/usage-feature.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-075 - Effective Selection Precedence Chain

```yaml
plan_unit_id: MS-075
unit_type: selection_policy
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  The canonical model source order is 1 explicit run-envelope override, 2 scoped owner policy for the
  active execution unit, 3 surface/stage default, 4 manually selected account default, 5 This project
  defaults list when a real Project applies, 6 Everywhere then factory defaults. Skip
  missing/inapplicable sources. Computer defaults, Persona preference, command-saved model, last-used
  state and provider default are not model selection rungs. Account defaults count only when the person
  explicitly sends the run to that account and no earlier source names a model; automatic account
  rotation never activates them. Preserve parent/managed ceilings, runnable routes, capability evidence,
  cost gates, requested/effective identity and resolver reasons. A build policy and a page default retain
  their existing meaning as technical detail. The Settings resolver supplies only the offered levels of
  the list, without inventing a model/effort field merge.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, provider compatibility, data contracts, or backend execution
  semantics rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-074
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Resolving the same run twice with identical inputs and eligible model choices selects the same model both times."
- "A manually selected account default enters the chain only for a run the person explicitly sends to that account, and it is not consulted when an earlier source names a model. When no earlier source names a model and the person explicitly sends the run to an account whose eligible default differs from the Project default, the resolver selects that account default."
- "Automatically rotating the account on a run with an explicit model preserves that requested model and ignores the new account default. If the parent ceiling excludes the requested model, the excluded model receives no dispatch and any effective route is recorded separately from the request."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: effective_selection_precedence_chain
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: effective_selection_precedence_chain
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0052
- 'source_ref:projects-pass2-20261103:S2/S3/N12; Jared: "I approve the outstanding questions with their recommended
  settings."; SETTINGS-PROPOSAL.md and PLANS-EDIT-PLAN.md §3 A'
preserved_exact_tokens:
- Explicit run-envelope override
- Persona preference
- Surface/tier/phase defaults
- Global/project config defaults
- Last-used state
- Internal/provider defaults
- effective selection MUST be deterministic
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-076 - Direct Coding Plan Runtime Surfaces

```yaml
plan_unit_id: MS-076
unit_type: provider_surface_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Alibaba Coding Plan, MiniMax M Plan, and Z.AI Coding Plan are direct-provider architectural surfaces
  that resolve through requested/effective runtime, model, effort, account, and capability disclosure while OpenCode remains
  implementation-reference evidence. MiniMax Coding Plan is the former-name/search alias of MiniMax M Plan (DL-259).
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, provider compatibility, data contracts, or backend execution
  semantics rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-074
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: direct_coding_plan_runtime_surfaces
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: direct_coding_plan_runtime_surfaces
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0053
preserved_exact_tokens:
- Alibaba Coding Plan
- MiniMax Coding Plan
- Z.AI Coding Plan
- OpenCode
- requested/effective runtime
- model
- effort
- account
- capability disclosure
- /usage/quota
- /model-discovery
negative_constraints: []
compatibility_only_notes:
- Implementation-reference status does not make OpenCode session identity, provider discovery, or provider-specific request
  shaping the PM canonical runtime identity.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Provider_OpenCode.md, ContractName:Plans/Multi-Account.md, ContractName:Plans/Prompt_Pipeline.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-077 - Coding Plan Product Labels In Picker Recommendation Surfaces

```yaml
plan_unit_id: MS-077
unit_type: gui_surface_rule
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: GUI recommendation and picker surfaces keep coding-plan branded products and pay-as-you-go products visible
  as separate selectable/runtime-facing account or provider entries.
gui_related: true
gui_classification_reason: The unit covers user-visible model/runtime display, editor gating, picker/recommendation, UI/artifact,
  or settings behavior.
split_recommended: false
depends_on:
- MS-076
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: coding_plan_product_labels_picker_recommendation
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: coding_plan_product_labels_picker_recommendation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0053
preserved_exact_tokens:
- coding-plan-branded products
- selectable/runtime-facing surface
- pay-as-you-go products
- GUI recommendation
- picker surfaces
- separate selectable/runtime-facing account or provider entries
negative_constraints:
- Coding-plan products must not be collapsed into an unbranded vendor family or smoothed into one vendor label.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Provider_OpenCode.md, ContractName:Plans/Multi-Account.md, ContractName:Plans/Prompt_Pipeline.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-078 - Interview GUI UX Gemini Stage Default

```yaml
plan_unit_id: MS-078
unit_type: surface_default_policy
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Interview GUI/UI/UX Gemini preference remains a surface/stage default at technical source 3 under §2
  when its existing trigger conditions match, no earlier source wins, Gemini is configured and capable,
  and validation stages do not auto-switch without explicit user or stage override.
gui_related: true
gui_classification_reason: The unit covers user-visible model/runtime display, editor gating, picker/recommendation, UI/artifact,
  or settings behavior.
split_recommended: false
depends_on:
- MS-075
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: interview_gui_ux_gemini_stage_default
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: interview_gui_ux_gemini_stage_default
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0054
preserved_exact_tokens:
- Interview GUI/UI/UX Gemini preference
- surface/stage default
- active surface = `interview`
- product_ux
- has_gui = true
- questioning
- research
- drafting
- review
- validation stages
- 'Interview GUI stage default: Gemini'
- Gemini unavailable
- explicit user override
negative_constraints:
- Validation stages do not auto-switch to Gemini unless the user or a stage override explicitly requests it.
- Gemini unavailability falls back to the normal precedence chain with no special-case retry loop.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-079 - Provider Persona Capability Matrix Baseline

```yaml
plan_unit_id: MS-079
unit_type: capability_matrix
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: The Provider Persona Capability Matrix evaluates capability and effort per runtime surface, preserves day-one
  direct, server-bridged, and CLI-bridged surfaces, and keeps provider-native agent/session files outside PM runtime canon.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, provider compatibility, data contracts, or backend execution
  semantics rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-074
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: provider_persona_capability_matrix_baseline
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: provider_persona_capability_matrix_baseline
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0054
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0055
preserved_exact_tokens:
- PERSONA-CAPABILITY-MATRIX
- Provider Persona Capability Matrix
- codex
- copilot
- opencode
- alibaba-coding-plan
- zai-coding-plan
- zai_coding_plan
- minimax-coding-plan
- gemini
- gemini-cli
- claude-code-cli
- cursor-cli
- Copilot-native subagent routing
negative_constraints:
- Capability and effort evaluation must be performed per runtime surface, not by loose provider-family assumptions.
- Provider-native agent or session files are not PM runtime canon.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Provider_OpenCode.md, ContractName:Plans/Run_Modes.md'
- 'ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Commands_System.md, ContractName:Plans/FinalGUISpec.md'
- 'ContractRef: ContractName:Plans/Provider_OpenCode.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/orchestrator-subagent-integration.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-080 - Capability Support Granularity And Adapter Routing

```yaml
plan_unit_id: MS-080
unit_type: adapter_policy
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Effective Persona-control support is the intersection of transport, model metadata, and runtime-path constraints,
  and adapter policy remains explicit for API-family routing, schema normalization, upstream identity, and provider-side router
  observation.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, provider compatibility, data contracts, or backend execution
  semantics rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-079
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: capability_support_granularity_adapter_routing
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: capability_support_granularity_adapter_routing
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0056
preserved_exact_tokens:
- transport support
- model-level support
- runtime constraint support
- responses
- chat
- model-language
- plain language model primitive selection
- Gemini/Vertex
- tool-schema
- anyOf
- numeric enums
- '#14788'
- '#12908'
- '#12827'
- '#12911'
- /observe
negative_constraints:
- PM must keep adapter policy explicit and must not assume one generic direct-provider loop is sufficient for all model families.
- Silent provider-side model changes are not allowed without requested/effective model disclosure.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-081 - Direct Coding Plan Adapter Identity Facts

```yaml
plan_unit_id: MS-081
unit_type: provider_adapter_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Direct coding-plan provider identities remain direct-provider runtime bucket entries with explicit SDK, env,
  API base, quota/reset, and family-mapping facts.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, provider compatibility, data contracts, or backend execution
  semantics rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-076
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: direct_coding_plan_adapter_identity_facts
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: direct_coding_plan_adapter_identity_facts
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0056
preserved_exact_tokens:
- MINIMAX_API_KEY
- ZHIPU_API_KEY
- '@ai-sdk/anthropic'
- '@ai-sdk/openai-compatible'
- https://api.z.ai/api/coding/paas/v4
- //api.z.ai/api/coding/paas/v4
- /reset
- zai_coding_plan
- zai-coding-plan
- direct_api
- alibaba_coding_plan
- minimax_coding_plan
- https://platform.minimaxi.com/docs/coding-plan/intro
negative_constraints:
- Alibaba Coding Plan, MiniMax M Plan, and Z.AI Coding Plan are not CLI-bridged surfaces merely because they use provider
  SDK adapters; MiniMax Coding Plan names the same entry only as a former-name/search alias.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-082 - Talkativeness Derived Persona Control

```yaml
plan_unit_id: MS-082
unit_type: derived_control_policy
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: talkativeness is a Persona instruction-layer control with the six-value user-visible scale that
  Plans/Personas.md section 3.2 defines, default model_default, mode overlays, and explicit per-thread override ordering; it does not
  require a transport matrix row.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, provider compatibility, data contracts, or backend execution
  semantics rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: talkativeness_derived_persona_control
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: talkativeness_derived_persona_control
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0057
preserved_exact_tokens:
- talkativeness
- talk_a_lot_more
- talk_more
- talk_a_little_more
- model_default
- talk_a_little_less
- talk_less
- plan mode
- ask mode
- agent mode
- persona_talkativeness
- instruction layer
- not through provider-native temperature/top-p semantics
negative_constraints:
- talkativeness is not a transport sampling knob and does not require its own transport matrix row.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-083 - Canonical Capability Snapshot Resolver Contract

```yaml
plan_unit_id: MS-083
unit_type: data_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: GUI disclosure and runtime filtering read support state, context-window limits, max-token limits,
  fallback-chain candidate evidence, and provenance from the canonical capability snapshot produced by the shared
  capability resolver and provider/model metadata inputs. Models §10.4.3 defines its typed shape, including
  the conditional account-routing fields, and §3.3.1 types its token limits. For decision disclosure, runtime and
  GUI consumers read requested/effective identity and fallback/clamp outcomes from the shared MS-135 resolver
  record for that decision. The immutable run activation snapshot pins the record by models_resolution_ref.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, provider compatibility, data contracts, or
  backend execution semantics rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-079
unblocks: []
acceptance_criteria:
- Snapshot rows expose context/max-token fields, fallback-chain entries, source refs, verification state, and
  staleness state.
- Every control and context-window disclosure shown to the user is derivable from the snapshot without ad hoc
  UI-only logic.
- Requested/effective model identity and fallback/clamp outcomes come from the selected resolver record, whose
  capability_snapshot_ref identifies the capability snapshot read by the decision.
- The snapshot carries the typed account-routing capability metadata whenever MS-084 applies.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: canonical_capability_snapshot_resolver_contract
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: canonical_capability_snapshot_resolver_contract
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0058
- DL-476; settings batch3 fix round r1, 2026-11-12
preserved_exact_tokens:
- canonical machine-readable snapshot contract
- provider_id
- transport
- model_id
- variant
- controls
- context_window_tokens
- max_input_tokens
- max_output_tokens
- effective_context_window_tokens
- fallback_chain
- capability_snapshot_id
- source_refs[]
- verification_state
- staleness_state
- persona_prompt_body
- persona_reasoning_effort
- documented
- empirical
- inferred
- resolved_capability_deltas[]
- pool_scope
- provider_entry
- cache is derivative
- no ad hoc UI-only logic
negative_constraints:
- Every control disclosure shown to the user must be derivable from the snapshot without ad hoc UI-only logic.
- Do not source snapshot fields from legacy platform_specs or platform_specs.rs.
- Do not hide requested/effective model differences, fallback, clamp, unsupported, inferred, stale, or opaque
  capability states.
compatibility_only_notes:
- platform_specs and platform_specs.rs are retired source-lineage only.
- The old persona_reasoning_effort capability token is an inert compatibility alias, not a Persona preference.
  Current effort capability is run-owned; current candidate_source follows Models §2 (the example uses config_default).
stale_retired_dispositions:
- Provider/model catalog snapshots carry boot_refresh_enabled, model_catalog_status, last_model_refresh_at,
  and selectable_unit_ids so boot-time refresh and stale catalog state remain inspectable.
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces
  were split where safe.
```

### MS-084 - Account Routing Capability Metadata Snapshot

```yaml
plan_unit_id: MS-084
unit_type: data_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Account-routing capability fields are part of the canonical snapshot when provider paths participate in multi-account
  selection, switching, or pressure routing, and unsupported or opaque facts remain explicitly disclosed.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, provider compatibility, data contracts, or backend execution
  semantics rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-083
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A provider path that takes part in multi-account selection, switching or pressure routing carries the account-routing capability fields in its canonical snapshot."
- "A provider path that lacks cooldown, retry-budget or reset countdown support is recorded as unsupported, opaque, inferred or stale rather than as a safely switchable account pool."
- "retry_budget, cooldown_until and reset_at appear on an account-health record only when the capability snapshot says the provider path supports or can infer them."
- "A provider path's switch_boundary names the event at which the route may hand off to another account, drawn from that path's own `supports_threshold_switch`, `supports_hard_exhaustion_detection`, `supports_manual_set_active` and `supports_cooldown` facts."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: account_routing_capability_metadata_snapshot
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: account_routing_capability_metadata_snapshot
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0058
preserved_exact_tokens:
- supports_multi_account
- account_identity_kind
- quota_signal_sources[]
- quota_signal_confidence
- supports_threshold_switch
- supports_hard_exhaustion_detection
- supports_rate_limit_detection
- supports_reset_countdown
- supports_manual_set_active
- supports_cooldown
- supports_retry_budget
- supports_role_scoped_account_pools
- switch_boundary
- provider_limit_notes?
- signal_source_kinds[]
- signal_confidence
- retry_budget?
- cooldown_until?
- reset_at?
- unsupported
- opaque
- inferred
- stale
negative_constraints:
- Providers lacking cooldown, retry-budget, or reset countdown support must not pretend the provider account pool is safely
  switchable.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-085 - Talkativeness Snapshot Bridge And GUI Gating Rule

```yaml
plan_unit_id: MS-085
unit_type: runtime_disclosure
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: talkativeness appears in the snapshot only when prompt-construction policy records the effective value, derives
  from persona_prompt_body support, and uses the same skipped disclosure and GUI/runtime gating source as other Persona controls.
gui_related: true
gui_classification_reason: The unit covers user-visible model/runtime display, editor gating, picker/recommendation, UI/artifact,
  or settings behavior.
split_recommended: false
depends_on:
- MS-082
- MS-083
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: talkativeness_snapshot_bridge_gui_gating
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: talkativeness_snapshot_bridge_gui_gating
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0058
preserved_exact_tokens:
- persona_prompt_body
- skipped
- GUI gating
- runtime disclosure
- second inconsistent source
negative_constraints:
- GUI gating and runtime disclosure must not invent a second inconsistent source for talkativeness.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-086 - Unsupported Persona Control Skip Disclosure

```yaml
plan_unit_id: MS-086
unit_type: runtime_disclosure
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Unsupported requested Persona controls are not silently ignored or shown as applied; they are recorded in
  skipped_persona_controls with reason and provider and exposed in UI.
gui_related: true
gui_classification_reason: The unit covers user-visible model/runtime display, editor gating, picker/recommendation, UI/artifact,
  or settings behavior.
split_recommended: false
depends_on:
- MS-083
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: unsupported_persona_control_skip_disclosure
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: unsupported_persona_control_skip_disclosure
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0059
preserved_exact_tokens:
- do not silently ignore it
- do not show it as applied
- skipped_persona_controls[]
- reason and provider
- expose that status in UI
- temperature
- top_p
- reasoning_effort
- unsupported by Claude Code transport
- unsupported by Cursor CLI transport
- provider does not expose effort knob
negative_constraints:
- Unsupported Persona controls must not be silently ignored or shown as applied.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-087 - Persona Control GUI Support States

```yaml
plan_unit_id: MS-087
unit_type: gui_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Persona-related model/runtime controls in GUI reflect provider support states as supported,
  partially_supported with warning badge and tooltip, or unsupported with explanatory disabled text.
  Persona model/depth controls are retired; this gating applies to remaining Persona answer controls and
  actual run model/effort choices.
gui_related: true
gui_classification_reason: The unit covers user-visible model/runtime display, editor gating, picker/recommendation, UI/artifact,
  or settings behavior.
split_recommended: false
depends_on:
- MS-086
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: persona_control_gui_support_states
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: persona_control_gui_support_states
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0060
preserved_exact_tokens:
- supported
- partially_supported
- unsupported
- warning badge
- explanatory tooltip
- disabled with explanatory text
- Reasoning effort
- Cursor CLI
- Temperature
- Claude Code
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-088 - Runtime Surface Effective Choice Display

```yaml
plan_unit_id: MS-088
unit_type: gui_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Run surfaces display effective runtime choices and skipped controls, including Persona name, selection reason,
  effective platform/model/variant/effort, and provider-support status examples.
gui_related: true
gui_classification_reason: The unit covers user-visible model/runtime display, editor gating, picker/recommendation, UI/artifact,
  or settings behavior.
split_recommended: false
depends_on:
- MS-074
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: runtime_surface_effective_choice_display
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: runtime_surface_effective_choice_display
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0061
preserved_exact_tokens:
- Persona name
- selection reason
- effective platform
- effective model
- effective variant/effort
- skipped controls
- 'Persona: Rust Engineer (Auto: Rust repo + code task)'
- 'Model: Codex GPT-5.3 (Persona preferred)'
- 'Platform: Codex (Available)'
- 'Skipped controls: temperature unsupported by provider'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-089 - OpenCode Role Baseline And Persona Canonicalization

```yaml
plan_unit_id: MS-089
unit_type: implementation_reference
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  OpenCode role object runtime shape is implementation-reference evidence; Puppet Master uses Persona as
  the canonical stored contract and adds provider capability disclosure instead of assuming all backends
  honor all knobs. Provider-native model/variant fields remain source evidence; PM Personas carry
  behaviour and answer controls only, while model/depth defaults resolve through §2/§7.2.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, provider compatibility, data contracts, or backend execution
  semantics rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: opencode_role_baseline_persona_canonicalization
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: opencode_role_baseline_persona_canonicalization
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0062
preserved_exact_tokens:
- OpenCode
- role object
- prompt
- model
- variant
- temperature
- topP
- permission
- options
- Persona as the canonical stored contract
- provider capability disclosure
negative_constraints: []
compatibility_only_notes:
- OpenCode demonstrates integrated runtime shape conceptually but is not PM canonical storage.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-090 - Effective Runtime Acceptance Criteria

```yaml
plan_unit_id: MS-090
unit_type: acceptance_criteria
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Acceptance criteria require effective runtime state to distinguish requested, effective, and skipped Persona
  controls, preserve requested_runtime and runtime outcomes, expose unsupported controls in editor/runtime UI, and show effective
  Persona/model/platform in history/event views.
gui_related: true
gui_classification_reason: The unit covers user-visible model/runtime display, editor gating, picker/recommendation, UI/artifact,
  or settings behavior.
split_recommended: false
depends_on:
- MS-074
- MS-086
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: effective_runtime_acceptance_criteria
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: effective_runtime_acceptance_criteria
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0063
preserved_exact_tokens:
- requested vs effective vs skipped Persona controls
- requested_runtime
- substituted
- clamped
- blocked
- retried_on_fallback
- editor UI
- runtime UI
- Provider capability matrix
- Chat/Interview/Builder/Orchestrator history/event views
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-091 - Provider Failure Class Versus Model Fallback

```yaml
plan_unit_id: MS-091
unit_type: runtime_policy
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Model/provider selection fallback remains separate from runtime retry classification. Retired Persona
  model fields are inert compatibility reads, never selection candidates or blockers; post-selection
  provider failures still map to the shared runtime taxonomy, including provider_transient, without a
  feature-local retry policy.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, provider compatibility, data contracts, or backend execution
  semantics rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-041
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: provider_failure_class_versus_model_fallback
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: provider_failure_class_versus_model_fallback
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0064
preserved_exact_tokens:
- Provider Failure-Class Alignment Addendum
- provider_transient
- unavailable Persona-preferred models
- normal selection chain
- shared runtime taxonomy
- provider-level retry defaults
negative_constraints:
- Provider-level retry defaults must not silently override the shared runtime retry/backoff matrix.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-092 - Runtime Retry Fallback Ownership Split And Attempt Snapshots

```yaml
plan_unit_id: MS-092
unit_type: runtime_policy
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: 'Model fallback and runtime retry are separate: selection decides requested/effective provider/model before
  execution, runtime policy decides retry/remediation/block/escalation after classified outcome, and each attempt retains
  requested/effective identifiers.'
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, provider compatibility, data contracts, or backend execution
  semantics rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-091
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Selection decides the requested and effective provider/model before execution, while runtime policy decides retry, remediation, block or escalation after the classified outcome."
- "Each attempt retains its requested and effective model/provider identifiers."
- "A provider or adapter never invents a model-local retry loop that bypasses runtime policy."
- "Model fallback changes the effective model only through the shared model-selection contract."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: runtime_retry_fallback_ownership_attempt_snapshots
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: runtime_retry_fallback_ownership_attempt_snapshots
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0065
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0066
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0067
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0068
preserved_exact_tokens:
- Runtime Retry / Fallback Ownership Addendum
- Ownership split
- Required attempt snapshots
- Fallback rule
- retried
- remediated
- blocked
- escalated
- requested and effective model/provider identifiers
negative_constraints:
- Providers and adapters may not invent model-local retry loops that bypass runtime policy.
- Model fallback may change the effective model only through the shared model-selection contract.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-093 - Requested Effective Model Retry Canonical Alignment

```yaml
plan_unit_id: MS-093
unit_type: runtime_policy
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Requested/effective model resolution stays separate from runtime retry policy; retries, remediation, and prerequisite-resumed
  work are new attempts with new attempt snapshots and no hidden model-local retry loops.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, provider compatibility, data contracts, or backend execution
  semantics rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-092
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A retry, a remediation and prerequisite-resumed work are each a new attempt with a new attempt snapshot."
- "No model-local retry loop runs hidden inside an already-running attempt."
- "Requested/effective model resolution stays separate from the runtime retry policy."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: requested_effective_model_retry_canonical_alignment
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: requested_effective_model_retry_canonical_alignment
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0069
preserved_exact_tokens:
- Requested/Effective Model and Retry Ownership Canonical Alignment
- new attempts
- new attempt snapshots
- prerequisite-resumed work
negative_constraints:
- Providers/adapters must not hide model-local retry loops inside an already-running attempt.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Requested/effective model resolution remains separate from runtime retry policy.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-094 - Attempt Snapshot Identity Stability Across Retries

```yaml
plan_unit_id: MS-094
unit_type: runtime_policy
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Attempt start persists stable requested/effective model snapshot identifiers, and retries/resumes cannot silently
  change model identity unless canonical runtime policy creates a new attempt with new snapshot IDs.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, provider compatibility, data contracts, or backend execution
  semantics rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-093
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Attempt start persists stable requested/effective model snapshot identifiers."
- "A retry or resume does not silently change model identity; only canonical runtime policy creating a new attempt with new snapshot IDs changes it."
- "Model fallback behaviour does not rewrite the blocked reason or the retry classification semantics."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: attempt_snapshot_identity_stability_retries
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: attempt_snapshot_identity_stability_retries
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0070
preserved_exact_tokens:
- attempt start
- stable requested/effective model snapshot identifiers
- retries and resumes
- new attempt
- new snapshot IDs
- blocked reason
- retry classification semantics
negative_constraints:
- Model fallback behavior MUST NOT rewrite blocked reason or retry classification semantics.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-095 - UI Artifact Snapshot ID Consumption

```yaml
plan_unit_id: MS-095
unit_type: gui_consumer_rule
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: UI and artifact surfaces read model snapshot IDs from attempt records rather than inferring model identity
  from provider names alone.
gui_related: true
gui_classification_reason: The unit covers user-visible model/runtime display, editor gating, picker/recommendation, UI/artifact,
  or settings behavior.
split_recommended: false
depends_on:
- MS-094
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: ui_artifact_snapshot_id_consumption
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: ui_artifact_snapshot_id_consumption
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0070
preserved_exact_tokens:
- UI and artifact surfaces
- model snapshot IDs
- attempt records
- provider names alone
negative_constraints:
- UI and artifact surfaces must not infer model identity from provider names alone.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-096 - Child Run Runtime Snapshot Visibility And Effort Resolution

```yaml
plan_unit_id: MS-096
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Child runs, crew members, and planning/runtime decisions keep requested/effective model/runtime fields visible,
  resolve effort intent before translating per target surface, and do not silently fallback explicit runtime requests.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, provider compatibility, data contracts, or backend execution
  semantics rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-074
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: child_run_runtime_snapshot_visibility_effort_resolution
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: child_run_runtime_snapshot_visibility_effort_resolution
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0071
preserved_exact_tokens:
- child runs
- crew members
- requested and effective model/runtime fields
- explicit child effort request
- child Persona or task preference
- weak parent hint
- target-surface default
- remapped effort values
- explicit runtime surface requests do not silently fallback
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/storage-plan.md, ContractName:Plans/assistant-chat-design.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-097 - Default Crew Runtime Settings And Copilot Normalization

```yaml
plan_unit_id: MS-097
unit_type: settings_model
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Default Crew Settings stores enablement and the crew, without per-member model/runtime defaults.
  A saved crew is an ordered list of Personas, one of them the lead, who coordinates the others and reports back.
  The first one is the lead until the person picks another, and again when the lead is taken out of the list. The Crew sheet opens with
  the lead as the coordinator of that start (CWR-037). The person can also pick Nobody. Then no member leads, each member
  works alone on its part, and the assistant of the chat hands out the parts and collects the results. A saved Crew has no model route either, neither for a member nor for the whole Crew:
  models are chosen in the Crew sheet when it starts. A crew is saved and deleted with cmd.crew.change (MS-223). Every invocation opens the Crew sheet; new Crew rows start from Everyday
  building, new Review rows from Checking finished work, other new rows from Everyday model. Each
  resolves the named row through §2; no Persona contributes a model. The sheet may override model/depth
  for that invocation, freezes requested/effective identity, and preserves whole-crew Copilot
  normalization because Copilot remains a crew-level provider constraint.
gui_related: true
gui_classification_reason: The unit covers user-visible model/runtime display, editor gating, picker/recommendation, UI/artifact,
  or settings behavior.
split_recommended: false
depends_on:
- MS-096
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Default Crew Settings stores enablement, an ordered list of Personas and which one of them is the lead, or that nobody is, with no per-member model or runtime default."
- "A crew of Planner, Builder and Tester has Tester picked as lead: it starts with Tester coordinating. Wrong: Planner coordinates because it stands first."
- "A crew is saved with Nobody as lead: after a restart it still has no lead, and it starts with the assistant of the chat as Coordinator. Wrong: its first Persona leads, or the crew cannot be saved."
- "A crew was saved before there was a lead: it starts with its first Persona coordinating, and nobody is asked. Wrong: it starts without a lead, or the list has to be saved again first."
- "Release crew is saved with Planner, Builder and Tester, with Planner as lead. Its page has no field for a model or a route. Start opens the sheet with the usual models filled in, and a model changed there holds for this start only. Wrong: a field Model route on the saved crew."
- "Every crew invocation opens the Crew sheet, with new Crew rows starting from Everyday building and new Review rows from Checking finished work."
- "The sheet may override model/depth for that invocation and freezes the requested/effective identity for it."
- "Copilot stays a crew-level provider constraint under whole-crew normalization, not a per-member freely mixed provider."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: default_crew_runtime_settings_copilot_normalization
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: default_crew_runtime_settings_copilot_normalization
  create_worknodes: false
source_lineage:
- 'Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: "yes to all". Option A of the card pm-choices (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--pm-choices.json), choice 10 of /mnt/Cursor/share/puppet-master/2026-12-22-ten-choices/index.html: a saved crew remembers no model route, models are chosen when it starts.'
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0071
preserved_exact_tokens:
- Default Crew
- enable or disable Default Crew
- ordered list of crew members
- per-member model selector
- per-member provider/runtime surface selector
- immediate normalization
- Copilot
- crew-level provider selection constraint
- not a per-member freely mixed provider
negative_constraints:
- Copilot is not a per-member freely mixed provider in the default crew editor.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/CLI_Bridged_Providers.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-098 - Provider Model Policy Inputs And Audit Scope

```yaml
plan_unit_id: MS-098
unit_type: audit_policy
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  The provider/model policy and audit surfaces preserve Persona and execution-unit axes and distinguish
  Everywhere, work Computer, optional Project and narrower worktree/run scopes. Device is relevant only
  to screen rows, never model execution. In No project, omit Project/worktree when absent; record the
  actual Server/Host/Environment. Local-model capacity rows consume the declared Computer ceiling after
  requested defaults resolve. The Default models list is the declared exception: Everywhere and optional
  Project only; Computer model defaults retire while host capacity ceilings remain.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, provider compatibility, data contracts, or backend execution
  semantics rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-075
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "The policy and audit surfaces preserve the Persona and Execution Unit Type axes and distinguish Everywhere, work Computer, optional Project and narrower worktree/run scopes."
- "Device is relevant only to screen rows and never to model execution."
- "The Default models list is the declared exception: Everywhere and optional Project only, with Computer model defaults retired while host capacity ceilings remain."
- "In No project, Project and worktree are omitted when absent and the actual Server/Host/Environment is recorded."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: provider_model_policy_inputs_audit_scope
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: provider_model_policy_inputs_audit_scope
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0072
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0073
- 'source_ref:projects-pass2-20261103:S1–S3/N12; Jared: "I approve the outstanding questions with their recommended
  settings."; SETTINGS-PROPOSAL.md and PLANS-EDIT-PLAN.md §3 A'
preserved_exact_tokens:
- Provider/model selection policy and audit addendum
- user-facing policy
- capability gating
- audit trail details
- Persona axis
- Code Analyzer
- Documentation Writer
- Execution Unit Type axis
- run
- node
- delegated_subagent
- Scope axis
- worktree
- project
- global
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- This addendum elaborates the canonical provider/model precedence owner section rather than replacing it.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```
### MS-099 - Provider Model Selection Precedence Chain

```yaml
plan_unit_id: MS-099
unit_type: selection_policy
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  The canonical model source order is 1 explicit run-envelope override, 2 scoped owner policy for the
  active execution unit, 3 surface/stage default, 4 manually selected account default, 5 This project
  defaults list when a real Project applies, 6 Everywhere then factory defaults. Skip
  missing/inapplicable sources. Computer defaults, Persona preference, command-saved model, last-used
  state and provider default are not model selection rungs. Account defaults count only when the person
  explicitly sends the run to that account and no earlier source names a model; automatic account
  rotation never activates them. Preserve parent/managed ceilings, runnable routes, capability evidence,
  cost gates, requested/effective identity and resolver reasons. A build policy and a page default retain
  their existing meaning as technical detail. The Settings resolver supplies only the offered levels of
  the list, without inventing a model/effort field merge.
gui_related: true
gui_classification_reason: The unit covers user-visible model/runtime selection, UI surface defaults, or inspector/audit presentation
  behavior.
split_recommended: false
depends_on:
- MS-075
- MS-098
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "In No project, an eligible surface default still supplies the requested model if no earlier source applies. Everywhere, then factory defaults, are reached only after the higher applicable sources are exhausted."
- "With no explicit override and different eligible models at the scoped owner and surface defaults, the active execution unit’s scoped owner policy supplies the requested model."
- "When the resolver reaches the defaults list in a real Project with eligible values at both levels, This project takes precedence over Everywhere."
- "When resolving list defaults, the Settings resolver uses only the offered levels and does not merge model and effort fields across levels."
- "With no run override, give the scoped owner policy a model excluded by a managed ceiling and the surface default a different eligible model. The higher-priority excluded model receives no dispatch."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: provider_model_selection_precedence_chain
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: provider_model_selection_precedence_chain
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0074
- 'source_ref:projects-pass2-20261103:S2/S3; Jared: "I approve the outstanding questions with their recommended
  settings."; SETTINGS-PROPOSAL.md and PLANS-EDIT-PLAN.md §3 A'
preserved_exact_tokens:
- --provider=X --model=Y
- Scoped owner policy
- execution_unit_type
- node-type uses Copilot
- Persona preference
- Surface or stage default
- code review prefers GPT-4
- Project or global config default
- Last-used state
- Provider default
- provider's canonical default model
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-100 - Settings Resolution Policy Modes

```yaml
plan_unit_id: MS-100
unit_type: settings_policy
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  The old conservative, standard and aggressive model-resolution policies are retired. Compatibility
  readers accept ai.models.resolution-policy as inert source data, show its retirement, and omit it from
  new Settings saves and transfer apply. The fixed six-source order in MS-005/099 always applies; old
  policy names and tier numbers remain historical receipt vocabulary only.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, data contracts, selection semantics, or backend audit behavior
  rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-099
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: settings_resolution_policy_modes
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: settings_resolution_policy_modes
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0075
- 'source_ref:projects-pass2-20261103:S2/S3; model-tier reconciliation; Jared: "I approve the outstanding questions
  with their recommended settings."; SETTINGS-PROPOSAL.md and PLANS-EDIT-PLAN.md §3 A'
preserved_exact_tokens:
- Conservative policy
- Standard policy
- default
- Aggressive policy
- settings tier 1
- tier 3+
- tiers 1-5
- tiers 1-7
- cheapest or fastest model
negative_constraints:
- Retired resolution policies never add, remove or reorder model sources.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs: []
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-101 - Provider Capability And Multi Account Selection Gate

```yaml
plan_unit_id: MS-101
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Provider selection checks required model and inference capabilities plus multi-account capability facts before
  any provider/account pool can be selected or switched.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, data contracts, selection semantics, or backend audit behavior
  rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-079
- MS-084
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Provider selection checks the required model and inference capabilities plus multi-account capability facts before a provider/account pool is selected or switched."
- "A provider/account pool is not selected or switched before the required multi-account capability modeling is available."
- "The multi-account check reads supports_multi_account with its signal sources and confidence, along with cooldown/retry-budget support and reset countdown support."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: provider_capability_multi_account_selection_gate
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: provider_capability_multi_account_selection_gate
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0076
preserved_exact_tokens:
- Capability check
- Multi-account capability check
- supports_multi_account
- signal sources/confidence
- cooldown/retry-budget support
- reset countdown support
- provider-specific limits
- account pressure interpretation
- rotation safety
- context length
- output length
- reasoning mode
negative_constraints:
- Provider/account pools must not be selected or switched before required multi-account capability modeling is available.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Media_Generation_and_Capabilities.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/usage-feature.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-102 - Cost Budget Fallback Concern

```yaml
plan_unit_id: MS-102
unit_type: audit_policy
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Cost gating skips models that exceed the active Persona cost budget and falls through; if all preferred models
  exceed budget or are unavailable, PM emits a concern and suggests cheaper alternatives or escalation rather than failing
  silently. Only a known cost above the budget skips a model; a model with an unknown price stays pickable, and every place
  that shows the choice shows its price as unknown (DL-2604).
gui_related: true
gui_classification_reason: The unit sets cost-gating policy and also requires the model picker to show an unknown price as
  unknown, which is user-visible GUI presentation (DL-2604).
split_recommended: false
depends_on:
- MS-101
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- A model whose known estimated cost is above the active Persona cost budget is skipped; a model whose price is unknown is
  not skipped, and the resolver record, the model picker and settlement or receipt text show its price as unknown, never as
  zero or as within budget (DL-2604).
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: cost_budget_fallback_concern
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: cost_budget_fallback_concern
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0076
preserved_exact_tokens:
- Cost gating
- active Persona's cost budget
- skip it and move to the next in the precedence chain
- Fallback
- emit a concern (not a silent failure)
- cheaper alternatives
- escalation
negative_constraints:
- Fallback must emit a concern and must not be a silent failure.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Media_Generation_and_Capabilities.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/usage-feature.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-103 - Clamp Substitution Reason Code Taxonomy

```yaml
plan_unit_id: MS-103
unit_type: data_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Requested/effective clamp and substitution decisions use the clamp/substitution reason-code family with exact
  reason codes for unavailable, routed, substituted, unsupported, clamped, unknown, and partial projection states.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, data contracts, selection semantics, or backend audit behavior
  rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-074
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: clamp_substitution_reason_code_taxonomy
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: clamp_substitution_reason_code_taxonomy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0076
preserved_exact_tokens:
- clamp/substitution
- model_unavailable
- model_routed_by_provider
- model_substituted
- effort_unsupported
- effort_clamped
- auth_family_capability_clamped
- capability_unknown
- instruction_projection_partial
- skill_projection_partial
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Media_Generation_and_Capabilities.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/usage-feature.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-104 - Clamp Substitution Semantics And Partial Evidence Disclosure

```yaml
plan_unit_id: MS-104
unit_type: audit_requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Clamp/substitution semantics distinguish PM inability from provider-side rerouting, unsupported effort from
  accepted-but-narrowed effort, and partial/unknown evidence from fully honored model, capability, or instruction state.
gui_related: true
gui_classification_reason: The unit covers user-visible model/runtime selection, UI surface defaults, or inspector/audit presentation
  behavior.
split_recommended: false
depends_on:
- MS-103
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: clamp_substitution_semantics_partial_evidence_disclosure
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: clamp_substitution_semantics_partial_evidence_disclosure
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0076
preserved_exact_tokens:
- /substitution
- PM inability
- provider-side rerouting
- unsupported effort controls
- accepted-but-narrowed effort controls
- partial or unknown evidence
- fully honored model/capability/instruction state
negative_constraints:
- UI must not present a fully honored model, capability, or instruction state when PM has only partial or unknown evidence.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Media_Generation_and_Capabilities.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/usage-feature.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```

### MS-105 - Selection Reason Payload Contract

```yaml
plan_unit_id: MS-105
unit_type: data_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Provider/model selection emits a selection_reason object carrying selected provider/model,
  precedence tier, optional fallback reason, alternatives considered, selection timestamp, and execution unit
  identity. The Selection reason and audit trail section defines its field types and per-route alternatives[]
  elements, with the router branch bound to MS-135. precedence_tier uses the versioned MS-005/099 1–6 order.
  The audit must identify the winning source level/key and actual work Server/Host/Environment. Record the
  actual Project ID in Project scope and null Project in app scope, as in CV-365. The audit context attachment in
  Selection reason and audit trail is carried on the selection_reason object itself as precedence_tier
  (integer 1–6, the MS-005/099 level of the winning source, so no second level field is added),
  selection_source_key (string, the winning source's own key, which is the winning tier's key on a direct selection
  and the routing policy the pinned router input names on MS-135's router branch, because resolver_matrix_entry
  keeps the route label)
  and work_context (server_id, execution_host_id,
  execution_environment_id and project_id string or null, the same four members WorkflowCommandContextV1 types),
  so every selection route binds the actual work context the same way.
  Original historical audit records retain
  their original tier version/bytes; a number from an older recipe is never silently reinterpreted. Computer
  capacity limits retain requested/effective and clamp reasons.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, data contracts, selection semantics, or backend
  audit behavior rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-099
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving
  coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: selection_reason_payload_contract
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: selection_reason_payload_contract
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0077
- 'source_ref:projects-pass2-20261103:S2/S3/N12; Jared: "I approve the outstanding questions with their recommended
  settings."; SETTINGS-PROPOSAL.md and PLANS-EDIT-PLAN.md §3 A'
- DL-476; settings batch3 fix round r1, 2026-11-12
preserved_exact_tokens:
- selection_reason
- selected_provider
- selected_model
- precedence_tier
- fallback_reason?
- 'alternatives: Array'
- selection_time_utc
- execution_unit_id
- '''openai'''
- '''anthropic'''
- '''github'''
- '''gpt-4'''
- '''claude-3-opus'''
- 1-7
negative_constraints: []
compatibility_only_notes:
- ModelPrecedenceAuditV2 / scoped_owner_ladder_v2 and models.strategy_tier_allowed describe historical audit
  decoding only. They preserve old numeric tiers/policy names without permitting them as current emitters,
  selection sources or Settings choices.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Models_System.md remains the provider/model owner while referenced docs consume the preserved contract.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: Primitive:Persona, Primitive:ExecutionUnitContext, ContractName:Plans/Executor_Protocol.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces
  were split where safe.
```

### MS-106 - Selection Reason Audit Trail Traceability

```yaml
plan_unit_id: MS-106
unit_type: audit_requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Selection metadata is logged so inspectors and auditors can trace why a model was chosen and what constraints
  were active.
gui_related: false
gui_classification_reason: The unit covers model/runtime policy, data contracts, selection semantics, or backend audit behavior
  rather than direct GUI presentation.
split_recommended: false
depends_on:
- MS-105
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The behavior is addressable through fine-grained Models_System PlanUnits instead of broad MS-001 source-preserving coverage.
- Exact tokens, examples, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Selection metadata is logged for each model choice, so an inspector can trace why that model was chosen."
- "The logged metadata records which constraints were active at the time of the selection."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: selection_reason_audit_trail_traceability
reasoning_tier: standard
context_scope: models_system_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: selection_reason_audit_trail_traceability
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0077
preserved_exact_tokens:
- inspectors
- auditors
- trace why a particular model was chosen
- constraints were active
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Selection reason metadata supports inspector and auditor traceability without creating WorkNodes.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: Primitive:Persona, Primitive:ExecutionUnitContext, ContractName:Plans/Executor_Protocol.md'
split_recommendation_reason: The covered span set is narrow enough for this PlanUnit; mixed GUI/backend surfaces were split
  where safe.
```
### MS-001 - Models System Retired Source-Preserving Bridge

```yaml
plan_unit_id: MS-001
unit_type: compatibility_disposition
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: MS-001 is retired to migration-lineage-only compatibility disposition after Phase 2B batch 099 because Models_System-S0001
  through Models_System-S0081 are covered by MS-002 through MS-106 or explicit structural, retired, and migration-coverage
  dispositions. MS-001 no longer carries source_preserving_planunit compile mode and must not own product coverage.
gui_related: false
gui_classification_reason: The live unit is retired migration-lineage compatibility only; GUI-related source coverage is carried
  by fine-grained Models_System PlanUnits and coverage_map proof.
split_recommended: false
depends_on:
- MS-099
- MS-100
- MS-101
- MS-102
- MS-103
- MS-104
- MS-105
- MS-106
unblocks: []
acceptance_criteria:
- MS-001 no longer uses node_compile_hint.mode source_preserving_planunit after Phase 2B batch 099.
- Models_System-S0001 through Models_System-S0081 product coverage is owned by MS-002 through MS-106 or explicit structural,
  retired, and migration-coverage dispositions.
- MS-001 remains only to preserve migration lineage for the former source-preserving bridge.
- The retired bridge does not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: migration_lineage
reasoning_tier: standard
context_scope: residual_plan_standardization
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: source_preserving_bridge_retired
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Models_System-S0080
preserved_exact_tokens:
- MS-001
- Models System Residual Source-Preserving PlanUnit
- source_preserving_planunit
- source_preserving_bridge_retired
- Owner / Consumer Map
- PlanUnits
- Migration Coverage
negative_constraints:
- MS-001 must not re-own Models_System-S0001 through Models_System-S0081 after Phase 2B batch 099.
- MS-001 must not use node_compile_hint.mode=source_preserving_planunit.
- Retired bridge lineage must not be treated as implementation-ready product coverage.
- The retired bridge must not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.
compatibility_only_notes:
- MS-001 remains only as a retired source-preserving bridge audit record for migration lineage.
- The token source_preserving_planunit is preserved for audit compatibility only and is not the node compile mode.
stale_retired_dispositions:
- The former MS-001 residual source-preserving bridge is retired by Phase 2B batch 099.
owner_boundary_notes:
- MS-002 through MS-106 and explicit coverage dispositions own Models_System product coverage after bridge retirement.
- Models_System-S0080 is migration-lineage coverage only after bridge retirement.
owner_hints:
- Plans/Models_System.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md'
- 'ContractRef: Primitive:Persona, Primitive:ExecutionUnitContext, ContractName:Plans/Executor_Protocol.md'
- 'ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md'
split_recommendation_reason: No split remains for the retired bridge; product coverage has been atomized or structurally dispositioned.
```
