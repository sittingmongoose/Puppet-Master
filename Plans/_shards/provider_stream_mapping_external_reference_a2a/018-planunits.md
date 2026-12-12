# Shard 018: PlanUnits

Source: `Plans/Provider_Stream_Mapping_External_Reference_A2A.md`

Source lines: L407-L2216

Source SHA256: `fdadc0b628cf8f0b0ba8416b69cd593bb1fe4f45aa8c27e00b2820430c1bd326`

---

## PlanUnits

### PSMERA-002 - Document Authority And Compliance Anchor

```yaml
plan_unit_id: PSMERA-002
unit_type: structural_anchor
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  This document remains the canonical live owner-section external reference for provider/A2A stream mapping
  and preserves product, runtime, storage, UI, and governance authority while following DRY_Rules,
  Contracts_V0, Puppet Master naming, and Decision_Policy deterministic defaults.
gui_related: true
gui_classification_reason: "This unit preserves owner-section metadata that names product/runtime/storage/UI/governance authority."
split_recommended: true
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
unblocks: []
acceptance_criteria:
  - "Document Authority And Compliance Anchor remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: plan_doc_authority_anchor
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0001"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0002"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0003"
preserved_exact_tokens:
  - "Provider Stream Mapping — External Reference (A2A Bridge)"
  - "Canonical owner-section requirements"
  - "product, runtime, storage, UI, and governance details"
  - "Provider-native correlation and approval scope"
  - "Compliance"
  - "Plans/DRY_Rules.md"
  - "Plans/Contracts_V0.md"
  - "Puppet Master"
  - "No open questions"
  - "Plans/Decision_Policy.md"
negative_constraints: []
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/DRY_Rules.md, ContractName:Plans/Contracts_V0.md, PolicyRule:Decision_Policy.md"
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/DRY_Rules.md"
  - "Plans/Contracts_V0.md"
  - "Plans/Decision_Policy.md"
split_recommendation_reason: "The authority span names mixed product/runtime/storage/UI/governance surfaces but remains a structural owner-section anchor, not implementation coverage by itself."
```

### PSMERA-003 - External-Only A2A Interop Boundary

```yaml
plan_unit_id: PSMERA-003
unit_type: constraint
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  A2A mappings are future-interop-only external bridge guidance: they inform adapter implementors but are
  rejected for PM-internal orchestration and must not redefine child-run supervision, crew coordination,
  timeout propagation, requested/effective runtime state, retry, resume, lineage, budgets, permissions, tools,
  billing, FileSafe, storage, prompt/cache, MCP lifecycle, or orchestrator ownership.
gui_related: false
gui_classification_reason: "This unit constrains external bridge ownership rather than visual presentation."
split_recommended: false
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "CBP-004"
unblocks: []
acceptance_criteria:
  - "External-Only A2A Interop Boundary remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: external_a2a_boundary
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0004"
preserved_exact_tokens:
  - "V0 normalized stream events"
  - "Plans/CLI_Bridged_Providers.md"
  - "canonical external-reference guide"
  - "not the SSOT for Puppet Master internal orchestration"
  - "/future-interop-only"
  - "A2A is REJECTED for internal PM orchestration"
  - "run budgets"
  - "permissions"
  - "tool dispatch"
  - "provider adapters"
  - "billing"
  - "file safety"
  - "storage integrity"
  - "prompt/cache behavior"
  - "MCP lifecycle"
  - "orchestrator ownership"
  - "/resume"
  - "circuit-breaker contract"
negative_constraints:
  - "A2A is rejected for internal PM orchestration."
  - "The external-only bridge may map provider reconnect /resume evidence to the circuit-breaker contract, but it must not redefine PM-internal retry, resume, or child-run semantics."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Contracts_V0.md"
  - "ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/storage-plan.md"
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/CLI_Bridged_Providers.md"
  - "Plans/Contracts_V0.md"
  - "Plans/orchestrator-subagent-integration.md"
  - "Plans/storage-plan.md"
```

### PSMERA-004 - Backend Non-Goal Owner Boundaries

```yaml
plan_unit_id: PSMERA-004
unit_type: constraint
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  This external-reference document does not own the V0 event envelope, persistent storage semantics, tool
  schemas, permissions, policy, transport mechanics beyond external bridge mapping, or PM-internal
  orchestration, child-run control messages, crew scheduling, or runtime ceilings.
gui_related: false
gui_classification_reason: "This unit preserves backend and runtime owner boundaries rather than visual presentation."
split_recommended: true
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "CBP-004"
unblocks: []
acceptance_criteria:
  - "Backend Non-Goal Owner Boundaries remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: non_goal_owner_boundary
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0005"
preserved_exact_tokens:
  - "Redefining the V0 event envelope"
  - "SSOT: `Plans/CLI_Bridged_Providers.md`"
  - "Defining persistent storage semantics"
  - "SSOT: `Plans/storage-plan.md`"
  - "Defining tool schemas, permissions, or policy"
  - "Plans/Tools.md"
  - "Plans/FileSafe.md"
  - "Specifying transport mechanics"
  - "external bridge mapping surface"
  - "PM-internal orchestration"
  - "child-run control messages"
  - "crew scheduling"
  - "runtime ceilings"
negative_constraints:
  - "This document must not redefine V0 event envelopes, persistent storage semantics, tool schemas, permissions, policy, or PM-internal orchestration."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/orchestrator-subagent-integration.md"
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/CLI_Bridged_Providers.md"
  - "Plans/storage-plan.md"
  - "Plans/Tools.md"
  - "Plans/FileSafe.md"
  - "Plans/orchestrator-subagent-integration.md"
```

### PSMERA-005 - UI And Widget Non-Goal Boundary

```yaml
plan_unit_id: PSMERA-005
unit_type: constraint
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  This document must not define UI/UX behavior or widget rendering; GUI, widget, and user-visible rendering
  consumers remain owned by the UI owner documents and only consume provider stream mapping outputs.
gui_related: true
gui_classification_reason: "This unit explicitly routes UI/UX and widget behavior to GUI owner documents."
split_recommended: true
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "AI-007"
  - "AI-008"
unblocks: []
acceptance_criteria:
  - "UI And Widget Non-Goal Boundary remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: gui_consumer_boundary
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0005"
preserved_exact_tokens:
  - "Defining UI/UX behavior or widget rendering"
  - "UI/UX"
  - "widget rendering"
  - "consumer"
  - "provider stream mapping"
negative_constraints:
  - "Provider Stream Mapping must not define UI/UX behavior or widget rendering."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Widget_System.md, ContractName:Plans/UI_Command_Catalog.md"
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/FinalGUISpec.md"
  - "Plans/Widget_System.md"
  - "Plans/UI_Command_Catalog.md"
```

### PSMERA-006 - DRY Reference Routing Table

```yaml
plan_unit_id: PSMERA-006
unit_type: reference
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  The DRY reference table preserves SSOT routing for the V0 event envelope, INV-001 tool correlation,
  canonical terms, user-project output artifacts, Decision Policy, HITL semantics, and Overseer
  responsibilities.
gui_related: false
gui_classification_reason: "This unit preserves reference routing and SSOT boundaries rather than visual presentation."
split_recommended: false
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "CBP-004"
  - "AI-003"
unblocks: []
acceptance_criteria:
  - "DRY Reference Routing Table remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: reference_routing
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0006"
preserved_exact_tokens:
  - "References (DRY)"
  - "V0 event envelope + event types table"
  - "Architecture invariant INV-001"
  - "Canonical terms"
  - "User-project output artifacts"
  - "Decision policy"
  - "HITL semantics"
  - "Overseer responsibilities"
  - "Plans/Glossary.md"
  - "Plans/Project_Output_Artifacts.md"
  - "Plans/human-in-the-loop.md"
negative_constraints: []
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/DRY_Rules.md#7, ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Architecture_Invariants.md#INV-001"
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/DRY_Rules.md"
  - "Plans/CLI_Bridged_Providers.md"
  - "Plans/Architecture_Invariants.md"
  - "Plans/Glossary.md"
  - "Plans/Project_Output_Artifacts.md"
  - "Plans/Decision_Policy.md"
  - "Plans/human-in-the-loop.md"
```

### PSMERA-007 - V0 Event Type Whitelist

```yaml
plan_unit_id: PSMERA-007
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  External bridge mappings may emit only the existing V0 event types text_delta, thinking_delta, tool_use,
  tool_result, usage, auth_state, diagnostic, error, and done; this document introduces no new event types and
  defers authoritative payload fields to CLI_Bridged_Providers.
gui_related: false
gui_classification_reason: "This unit defines provider stream event types rather than visual presentation."
split_recommended: false
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "CBP-007"
unblocks: []
acceptance_criteria:
  - "V0 Event Type Whitelist remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: provider_stream_event_whitelist
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0007"
preserved_exact_tokens:
  - "V0-safe primitives used"
  - "No new event types are introduced"
  - "text_delta"
  - "thinking_delta"
  - "tool_use"
  - "tool_result"
  - "usage"
  - "auth_state"
  - "diagnostic"
  - "error"
  - "done"
  - "emit only these types"
  - "authoritative payload-field definitions live in `Plans/CLI_Bridged_Providers.md`"
negative_constraints:
  - "This document introduces no new V0 event types."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, Gate:GATE-009"
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/CLI_Bridged_Providers.md"
```

### PSMERA-008 - Diagnostic Categories And Namespacing

```yaml
plan_unit_id: PSMERA-008
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  Provider-specific diagnostics must use type diagnostic with only reserved category values, required details
  keys, and provider/source context under diagnostic.details.source; adapters must not invent new categories,
  and tier_boundary remains preserved as compatibility-sensitive stream-schema evidence.
gui_related: false
gui_classification_reason: "This unit defines diagnostic category and details semantics rather than visual presentation."
split_recommended: false
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "PSMERA-007"
  - "CBP-007"
  - "AI-003"
unblocks: []
acceptance_criteria:
  - "Diagnostic Categories And Namespacing remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: diagnostic_category_contract
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0008"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0009"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0010"
preserved_exact_tokens:
  - "type: \"diagnostic\""
  - "category"
  - "diagnostic.details.source"
  - "external_ref_native"
  - "a2a"
  - "run_started"
  - "run_finished"
  - "step_started"
  - "step_finished"
  - "tier_boundary"
  - "handoff"
  - "input_required"
  - "input_provided"
  - "artifact_update"
  - "artifact_data_part"
  - "artifact_file_part"
  - "raw_observation"
  - "overseer_audit_started"
  - "overseer_reviewer_spawned"
  - "overseer_reviewer_verdict"
  - "overseer_audit_consensus"
  - "overseer_audit_verdict"
  - "Adapters MUST NOT invent new categories"
negative_constraints:
  - "Provider/source-specific diagnostics must be namespaced via diagnostic.details.source."
  - "Adapters must not invent new diagnostic categories."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Architecture_Invariants.md#INV-001, Gate:GATE-009"
  - "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Glossary.md, ContractName:Plans/Executor_Protocol.md, Gate:GATE-009"
  - "ContractRef: ContractName:Plans/DRY_Rules.md#2-dont-duplicate-canonical-contracts, Gate:GATE-009"
compatibility_only_notes:
  - "`tier_boundary` remains compatibility-sensitive because it embeds Phase/Task/Subtask/Iteration details in a reserved diagnostic category."
stale_retired_dispositions:
  - "`tier_boundary` is compatibility/stale-sensitive until owner docs replace or version the stream category."
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/CLI_Bridged_Providers.md"
  - "Plans/Architecture_Invariants.md"
  - "Plans/Glossary.md"
  - "Plans/Executor_Protocol.md"
  - "Plans/DRY_Rules.md"
```

### PSMERA-009 - Native Content Usage And Error Mappings

```yaml
plan_unit_id: PSMERA-009
unit_type: provider_adapter_contract
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  Native external-framework text, stream, usage, termination, run-completion, and error events map to V0
  text_delta, usage, diagnostic, error, and done outputs without schema expansion; terminal diagnostics derive
  outcome and done status from upstream completion evidence.
gui_related: false
gui_classification_reason: "This unit maps native provider content, usage, terminal, and error events rather than visual presentation."
split_recommended: true
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "PSMERA-007"
  - "PSMERA-008"
unblocks: []
acceptance_criteria:
  - "Native Content Usage And Error Mappings remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: native_content_usage_mapping
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0011"
preserved_exact_tokens:
  - "BaseEvent"
  - "wrap_event"
  - "StreamEvent"
  - "TextEvent"
  - "UsageSummaryEvent"
  - "TerminationEvent"
  - "ErrorEvent"
  - "RunCompletionEvent"
  - "text_delta"
  - "usage"
  - "diagnostic"
  - "error"
  - "done"
  - "payload.text"
  - "prompt_tokens"
  - "completion_tokens"
  - "total_cost"
  - "termination_reason"
  - "upstream_error"
  - "done.status"
negative_constraints: []
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Architecture_Invariants.md#INV-001, Gate:GATE-009"
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/CLI_Bridged_Providers.md"
  - "Plans/Contracts_V0.md"
  - "Plans/usage-feature.md"
```

### PSMERA-010 - Native Tool Lifecycle Mappings

```yaml
plan_unit_id: PSMERA-010
unit_type: provider_adapter_contract
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  Native ToolCallEvent, ToolResponseEvent, FunctionCallEvent, and FunctionResponseEvent map to correlated
  tool_use and tool_result lifecycles; legacy FunctionCallEvent duplicates are retained as raw_observation
  when ToolCallEvent already represents the logical call.
gui_related: false
gui_classification_reason: "This unit maps tool lifecycle events rather than visual presentation."
split_recommended: true
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "PSMERA-007"
  - "PSMERA-008"
  - "CBP-008"
  - "CBP-009"
  - "AI-003"
unblocks: []
acceptance_criteria:
  - "Native Tool Lifecycle Mappings remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
  - "An event whose upstream lists carry two calls and two responses yields two tool_use and two tool_result lifecycles, each result joined to its own call by the shared tool_use_id rather than collapsed into one pair."
  - "A FunctionCallEvent that duplicates an already represented ToolCallEvent is kept as raw_observation instead of emitting a second tool lifecycle."
  - "A FunctionResponseEvent with a correlated prior tool_use emits one tool_result joined to that call, and a response with no correlated call gets a synthesized placeholder tool_use instead of an orphan result."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: native_tool_lifecycle_mapping
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0011"
preserved_exact_tokens:
  - "ToolCallEvent"
  - "ToolResponseEvent"
  - "FunctionCallEvent"
  - "FunctionResponseEvent"
  - "tool_use"
  - "tool_result"
  - "tool_calls"
  - "ToolCall.id"
  - "ToolCall.function.name"
  - "ToolCall.function.arguments"
  - "tool_call_id"
  - "<unknown>"
  - "raw_observation"
  - "avoid double-emitting tool lifecycles"
negative_constraints:
  - "Legacy FunctionCallEvent must not double-emit a tool lifecycle when ToolCallEvent is already observed for the same logical call."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Architecture_Invariants.md#INV-001, Gate:GATE-009"
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/Tools.md"
  - "Plans/FileSafe.md"
  - "Plans/CLI_Bridged_Providers.md"
```

### PSMERA-011 - Native HITL Handoff And Raw Observation Mappings

```yaml
plan_unit_id: PSMERA-011
unit_type: provider_adapter_contract
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  Native InputRequestEvent and InputResponseEvent map to input_required and input_provided diagnostics,
  transition events map to handoff diagnostics, and selection/code/function execution observations remain
  raw_observation diagnostics rather than first-class V0 steps or tools.
gui_related: false
gui_classification_reason: "This unit maps lifecycle diagnostics rather than visual presentation."
split_recommended: true
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "PSMERA-008"
unblocks: []
acceptance_criteria:
  - "Native HITL Handoff And Raw Observation Mappings remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: native_lifecycle_hitl_handoff_mapping
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0011"
preserved_exact_tokens:
  - "InputRequestEvent"
  - "InputResponseEvent"
  - "AfterWorksTransitionEvent"
  - "OnContextConditionTransitionEvent"
  - "OnConditionLLMTransitionEvent"
  - "ReplyResultTransitionEvent"
  - "SelectSpeakerEvent"
  - "ExecuteCodeBlockEvent"
  - "ExecuteFunctionEvent"
  - "input_required"
  - "input_provided"
  - "handoff"
  - "after_work"
  - "on_context_condition"
  - "on_condition"
  - "reply_result"
  - "raw_observation"
  - "not treated as a first-class step boundary"
  - "not mapped to `tool_use`"
negative_constraints:
  - "SelectSpeakerEvent is not treated as a first-class step boundary in V0."
  - "ExecuteCodeBlockEvent is not mapped to tool_use; code execution goes through Puppet Master tool policy."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Architecture_Invariants.md#INV-001, Gate:GATE-009"
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/human-in-the-loop.md"
  - "Plans/Executor_Protocol.md"
  - "Plans/Tools.md"
```

### PSMERA-012 - A2A Discovery Task Identity And Cache Boundary

```yaml
plan_unit_id: PSMERA-012
unit_type: constraint
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  A2A AgentCard, Task, Message, Part, and Artifact concepts remain external bridge evidence: AgentCard cannot
  replace PM registries or capability contracts, terminal A2A Tasks are immutable, A2A transports remain
  provider transport variants, and cross-task prompt cache reuse requires explicit provider evidence within a
  PM-owned session or adapter-continuity boundary.
gui_related: false
gui_classification_reason: "This unit defines external A2A identity and cache boundaries rather than visual presentation."
split_recommended: true
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "PSMERA-003"
  - "CBP-013"
  - "PP-017"
unblocks: []
acceptance_criteria:
  - "A2A Discovery Task Identity And Cache Boundary remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
  - "An AgentCard stays external bridge evidence and does not replace the PM registry, permission ceiling, runtime snapshot or provider capability contract."
  - "Once an A2A Task is terminal, a continuation or recovery proceeds through PM-owned resume, retry or attempt lineage, and the terminal Task is not reopened or rewritten."
  - "Cross-task prompt cache reuse needs explicit provider evidence within a PM-owned session or adapter-continuity boundary, so A2A task continuity alone does not justify it."
  - "An A2A transport stays a provider transport variant, so a JSON-RPC 2.0 or gRPC route does not become a PM transport of its own."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: a2a_identity_boundary
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0012"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0013"
preserved_exact_tokens:
  - "Mapping table 2"
  - "A2A discovery and task identity boundary"
  - "AgentCard"
  - "well-known URL"
  - "provider-native capability evidence"
  - "PM registry"
  - "permission ceiling"
  - "runtime snapshot"
  - "provider capability contract"
  - "contextId"
  - "context_id"
  - "terminal"
  - "immutable"
  - "PM-owned resume, retry, or attempt lineage"
  - "JSON-RPC 2.0"
  - "HTTP(S)"
  - "gRPC"
  - "HTTP+JSON/REST"
  - "Task"
  - "Message"
  - "Part"
  - "Artifact"
  - "STABLE PREFIXES"
  - "Cross-task cache reuse"
negative_constraints:
  - "AgentCard metadata must never replace the PM registry, permission ceiling, runtime snapshot, or provider capability contract."
  - "Cross-task cache reuse must be explicit provider evidence, not assumed from A2A task continuity."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Architecture_Invariants.md#INV-001, Gate:GATE-009"
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/CLI_Bridged_Providers.md"
  - "Plans/Prompt_Pipeline.md"
  - "Plans/Contracts_V0.md"
```

### PSMERA-013 - A2A Protocol Event Mappings

```yaml
plan_unit_id: PSMERA-013
unit_type: provider_adapter_contract
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  A2A TaskState, Message, Part/TextPart/DataPart, Artifact, TaskArtifactUpdateEvent, TaskStatus,
  ServiceResponse, and A2aRemoteAgent concepts map to V0 diagnostics, text_delta, and artifact handling while
  preserving A2A as external bridge evidence rather than a PM runtime mode.
gui_related: false
gui_classification_reason: "This unit maps A2A protocol states and payloads rather than visual presentation."
split_recommended: true
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "PSMERA-007"
  - "PSMERA-008"
  - "PSMERA-012"
unblocks: []
acceptance_criteria:
  - "A2A Protocol Event Mappings remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: a2a_protocol_mapping
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0013"
preserved_exact_tokens:
  - "TaskState.submitted"
  - "TaskState.working"
  - "TaskState.input_required"
  - "TaskState.completed"
  - "updater.complete()"
  - "Message"
  - "TextPart"
  - "DataPart"
  - "Artifact"
  - "TaskArtifactUpdateEvent"
  - "TaskStatus"
  - "ServiceResponse"
  - "A2aRemoteAgent"
  - "diagnostic"
  - "run_started"
  - "step_started"
  - "input_required"
  - "run_finished"
  - "done"
  - "text_delta"
  - "artifact_update"
  - "artifact_data_part"
  - "streaming_text"
  - "remote protocol"
negative_constraints:
  - "A2A protocol mappings must not make A2A a PM-native orchestration or runtime mode."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Architecture_Invariants.md#INV-001, Gate:GATE-009"
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/CLI_Bridged_Providers.md"
  - "Plans/Project_Output_Artifacts.md"
```

### PSMERA-014 - Tool ID Synthesis And INV-001 Reconciliation

```yaml
plan_unit_id: PSMERA-014
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  When upstream tool IDs are missing, adapters synthesize stable tool_use_id values as
  pm-synth-{run_id}-{seq}, enforce INV-001 by ensuring every tool_use has exactly one tool_result or synthetic
  result, synthesize placeholder tool_use records for orphaned results, and preserve duplicate or extra
  results as raw_observation diagnostics.
gui_related: false
gui_classification_reason: "This unit defines tool correlation mechanics rather than visual presentation."
split_recommended: false
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "PSMERA-010"
  - "AI-003"
  - "CBP-015"
unblocks: []
acceptance_criteria:
  - "Tool ID Synthesis And INV-001 Reconciliation remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
  - "A missing upstream tool ID is replaced by a stable tool_use_id of the form pm-synth-{run_id}-{seq}, so the synthesized id traces back to its run."
  - "Every tool_use gets exactly one tool_result or synthetic result, so no second result lands on the same tool_use."
  - "An orphaned tool result gets a synthesized placeholder tool_use record, so a tool_result never appears without its tool_use."
  - "A duplicate or extra tool result is kept as raw_observation diagnostics instead of as a second tool_result."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: tool_correlation_contract
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0015"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0021"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0031"
preserved_exact_tokens:
  - "tool_call_id"
  - "ToolCall.id"
  - "pm-synth-{run_id}-{seq}"
  - "INV-001"
  - "tool_use"
  - "tool_result"
  - "orphaned IDs are impossible"
  - "tool_name = `\"<unknown>\"`"
  - "arguments = `null`"
  - "missing_tool_result"
  - "exactly one `tool_result`"
  - "raw_observation"
  - "Pattern C"
  - "Two-phase tool lifecycle with reconciliation"
negative_constraints:
  - "A tool_result must not be emitted without a corresponding tool_use."
  - "Every tool_use gets exactly one matching tool_result or synthetic result."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/Architecture_Invariants.md#INV-001, Gate:GATE-009"
  - "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, Gate:GATE-009"
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/Architecture_Invariants.md"
  - "Plans/CLI_Bridged_Providers.md"
  - "Plans/Tools.md"
```

### PSMERA-015 - Deduplication And Raw Observation Retention

```yaml
plan_unit_id: PSMERA-015
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  Adapters maintain a 10,000-entry LRU seen-set keyed by upstream uuid and a 500-entry raw-event ring buffer;
  duplicate events are dropped or diagnostically bounded, original upstream type discriminators are retained,
  and richer payloads are preserved through diagnostic.details or persisted artifacts instead of being
  dropped.
gui_related: false
gui_classification_reason: "This unit defines bounded diagnostics and raw observation retention rather than visual presentation."
split_recommended: false
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "PSMERA-008"
  - "CBP-009"
  - "POA-039"
unblocks: []
acceptance_criteria:
  - "Deduplication And Raw Observation Retention remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
  - "A second copy of an upstream event whose uuid is still in the seen-set does not repeat the event’s normal output. The adapter may emit a truncated raw_observation diagnostic for that duplicate."
  - "Inserting a new distinct uuid into a full 10,000-entry seen-set evicts the least recently used entry from that set."
  - "The separate raw-event ring is bounded at 500 entries. A retained event’s raw_observation carries the upstream wrapped type name in details.event_type_name."
  - "For richer upstream data retained beyond the normalized event, the adapter preserves the payload through diagnostic.details or a persisted artifact, subject to the raw buffer’s retention and truncation rules."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: raw_observation_dedup_contract
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0016"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0020"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0029"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0030"
preserved_exact_tokens:
  - "uuid"
  - "bounded seen-set"
  - "capacity: 10 000 entries"
  - "LRU eviction"
  - "duplicate `uuid`"
  - "silently dropped"
  - "raw_observation"
  - "bounded ring buffer"
  - "capacity: 500 entries"
  - "event_type_name"
  - "wrap_event"
  - "truncated"
  - "4 KiB"
  - "type discriminator"
  - "content payload"
  - "Pattern A"
  - "Pattern B"
  - "Lossless-where-possible"
  - "diagnostic.details"
  - "persist it as artifacts"
negative_constraints: []
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, Gate:GATE-009"
  - "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/newfeatures.md, Gate:GATE-009"
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/Project_Output_Artifacts.md"
  - "Plans/newfeatures.md"
  - "Plans/CLI_Bridged_Providers.md"
```

### PSMERA-016 - HITL Pause Resume Context Semantics

```yaml
plan_unit_id: PSMERA-016
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  InputRequestEvent and TaskState.input_required produce an input_required diagnostic, context_id is preserved
  or deterministically synthesized, the run enters a paused state without done, seq continues from the pause
  point, and input_provided resumes normal event emission even when upstream A2A polling treats input_required
  as completion.
gui_related: false
gui_classification_reason: "This unit defines HITL pause/resume stream semantics rather than visual presentation."
split_recommended: false
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "PSMERA-008"
  - "PSMERA-011"
  - "OSI-411"
  - "OSI-420"
unblocks: []
acceptance_criteria:
  - "HITL Pause Resume Context Semantics remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
  - "An InputRequestEvent or a TaskState.input_required produces an input_required diagnostic, and the run enters paused with no done event."
  - "For an A2A pause the emitted context_id is the upstream task.context_id, for a native InputRequestEvent it is the synthesized pm-hitl-{run_id}-{seq}, and the later input_provided diagnostic carries that same context_id."
  - "After input_provided, event emission resumes and the seq counter continues from the pause point rather than restarting."
  - "An upstream A2A poll that reports input_required as complete does not cause a done event."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: hitl_pause_resume_contract
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0017"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0032"
preserved_exact_tokens:
  - "InputRequestEvent"
  - "TaskState.input_required"
  - "input_required"
  - "details.prompt_text"
  - "details.context_id"
  - "task.context_id"
  - "pm-hitl-{run_id}-{seq}"
  - "paused"
  - "No `done` event is emitted"
  - "seq counter"
  - "InputResponseEvent"
  - "input_provided"
  - "same `context_id`"
  - "_is_task_completed"
  - "non-terminal pause"
  - "resumable"
  - "Pattern D"
negative_constraints:
  - "Input-required is a non-terminal pause; no done event is emitted solely because upstream A2A polling treats input_required as complete."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/human-in-the-loop.md, Gate:GATE-009"
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/human-in-the-loop.md"
  - "Plans/CLI_Bridged_Providers.md"
```

### PSMERA-017 - Auth Barrier Mapping

```yaml
plan_unit_id: PSMERA-017
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  When authenticated A2A card fetches or bridge transport detect an authentication barrier, the adapter emits
  auth_state using the CLI_Bridged_Providers auth state machine and must not attempt autonomous
  re-authentication because auth recovery policy is owned by the PM auth subsystem.
gui_related: false
gui_classification_reason: "This unit maps auth barriers into auth state rather than visual presentation."
split_recommended: false
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "PSMERA-008"
  - "CBP-014"
unblocks: []
acceptance_criteria:
  - "Auth Barrier Mapping remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
  - "When an authenticated card fetch or the bridge transport hits an authentication barrier, the adapter emits auth_state through the CLI_Bridged_Providers auth state machine."
  - "The adapter does not attempt re-authentication on its own, because auth recovery policy belongs to the PM auth subsystem."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: auth_state_mapping_contract
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0018"
preserved_exact_tokens:
  - "supports_authenticated_extended_card"
  - "_get_agent_card"
  - "authentication barrier"
  - "auth-required response/state"
  - "auth_state"
  - "payload.state"
  - "auth state machine"
  - "Auth recovery policy"
  - "prompts, device flows, key refresh"
  - "adapter MUST NOT attempt re-authentication autonomously"
negative_constraints:
  - "The adapter must not attempt re-authentication autonomously."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Contracts_V0.md, Gate:GATE-009"
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/CLI_Bridged_Providers.md"
  - "Plans/Contracts_V0.md"
  - "Plans/Multi-Account.md"
```

### PSMERA-018 - Artifact Persistence And Streaming Projection

```yaml
plan_unit_id: PSMERA-018
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  Binary and non-text A2A artifacts must never inline into normalized text; adapters persist artifacts, emit
  artifact_update, artifact_data_part, or artifact_file_part diagnostics with artifact metadata, and project
  text_delta only where text projection is safe while retaining full data or chunk metadata.
gui_related: false
gui_classification_reason: "This unit governs artifact persistence and stream projection rather than visual presentation."
split_recommended: false
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "PSMERA-013"
  - "PSMERA-015"
  - "POA-001"
unblocks: []
acceptance_criteria:
  - "Artifact Persistence And Streaming Projection remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
  - "Binary content never appears in the V0 normalized stream, so a binary artifact does not inline into text_delta."
  - "An artifact is persisted to the artifact store and reported through an artifact_update, artifact_data_part or artifact_file_part diagnostic that carries its artifact metadata."
  - "Text projects to text_delta only where the projection is safe, and the full data or chunk metadata is retained alongside the projection."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: artifact_stream_contract
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0019"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0030"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0033"
preserved_exact_tokens:
  - "Binary content MUST NOT appear"
  - "V0 normalized stream"
  - "artifact store"
  - "artifact_id"
  - "artifact_update"
  - "artifact_name"
  - "append"
  - "last_chunk"
  - "part_kind"
  - "TextPart"
  - "DataPart"
  - "mixed"
  - "artifact_file_part"
  - "file_path"
  - "persisted = `true`"
  - "text projection"
  - "text_delta"
  - "chunk metadata"
  - "Pattern E"
  - "update_artifact_to_streaming"
negative_constraints:
  - "Binary content must not appear in the V0 normalized stream."
  - "Non-text/binary data must not be inlined into text_delta."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Project_Output_Artifacts.md, Gate:GATE-009"
  - "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/newfeatures.md, ContractName:Plans/Architecture_Invariants.md#INV-001, ContractName:Plans/Project_Output_Artifacts.md, Gate:GATE-009"
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/Project_Output_Artifacts.md"
  - "Plans/storage-plan.md"
  - "Plans/CLI_Bridged_Providers.md"
```

### PSMERA-019 - Terminal Done Arbitration

```yaml
plan_unit_id: PSMERA-019
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  When upstream emits multiple terminal indicators such as TerminationEvent or RunCompletionEvent, the adapter
  emits exactly one final done event, prefers RunCompletionEvent semantics when available, and preserves extra
  terminal indicators as raw_observation diagnostics without causing additional done events.
gui_related: false
gui_classification_reason: "This unit defines terminal event arbitration rather than visual presentation."
split_recommended: false
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "PSMERA-008"
  - "AI-003"
unblocks: []
acceptance_criteria:
  - "Terminal Done Arbitration remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
  - "When a TerminationEvent and a RunCompletionEvent both arrive, the adapter emits exactly one final done event."
  - "The single done follows RunCompletionEvent semantics when that indicator is available."
  - "Extra terminal indicators are kept as raw_observation diagnostics and cause no additional done events."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: terminal_done_arbitration
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0022"
preserved_exact_tokens:
  - "Terminal event arbitration"
  - "exactly one `done`"
  - "done event"
  - "final"
  - "TerminationEvent"
  - "RunCompletionEvent"
  - "Prefer `RunCompletionEvent` semantics"
  - "additional terminal indicators"
  - "raw_observation"
  - "MUST NOT cause additional `done` events"
negative_constraints:
  - "Additional terminal indicators must not cause additional done events."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Architecture_Invariants.md#INV-001, Gate:GATE-009"
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/CLI_Bridged_Providers.md"
  - "Plans/Architecture_Invariants.md"
```

### PSMERA-020 - Overseer Audit Diagnostic Protocol

```yaml
plan_unit_id: PSMERA-020
unit_type: audit_requirement
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  Overseer subjective audits at tier boundaries must be reconstructable from V0 diagnostic categories for
  audit start, reviewer spawn, reviewer verdict, consensus, and final verdict, including forced remediation
  when subjective audit findings override a deterministic verifier pass.
gui_related: false
gui_classification_reason: "This unit defines audit diagnostics rather than visual presentation."
split_recommended: true
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "PSMERA-008"
  - "AI-039"
unblocks: []
acceptance_criteria:
  - "Overseer Audit Diagnostic Protocol remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
  - "A subjective audit at a tier boundary can be reconstructed from the diagnostic stream alone, from audit start through reviewer spawn, reviewer verdict, consensus and final verdict."
  - "When subjective audit findings override a deterministic verifier pass, the stream shows verifier_passed next to forced_remediation."
  - "A boundary audit spawns exactly 2 reviewer subagents, so the audit shows two reviewer verdicts before its consensus."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: overseer_audit_diagnostics
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0023"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0024"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0025"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0026"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0027"
preserved_exact_tokens:
  - "Overseer subjective audit protocol instrumentation"
  - "tier boundaries"
  - "start-of-tier"
  - "end-of-tier"
  - "overseer_audit_started"
  - "overseer_reviewer_spawned"
  - "overseer_reviewer_verdict"
  - "overseer_audit_consensus"
  - "overseer_audit_verdict"
  - "exactly 2 reviewer subagents"
  - "R1, R2"
  - "accept"
  - "remediate"
  - "escalate"
  - "verifier_passed"
  - "forced_remediation"
  - "legitimate outcome"
  - "auditable"
  - "diagnostic stream alone"
negative_constraints: []
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/Glossary.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/CLI_Bridged_Providers.md, Gate:GATE-009"
compatibility_only_notes:
  - "Tier-boundary wording is preserved as compatibility-sensitive diagnostic-schema evidence."
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/Glossary.md"
  - "Plans/Executor_Protocol.md"
  - "Plans/CLI_Bridged_Providers.md"
```

### PSMERA-021 - Retry And Remediation Lineage Continuity

```yaml
plan_unit_id: PSMERA-021
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  Provider/A2A normalization must preserve continuity for the shared runtime scheduler packet, including
  attempt identity evidence where exposed, failure_class distinctions, input_provided, forced remediation,
  malformed artifact streaming, interruption/resume signals, origin_failure_event_id, remediation generation,
  scheduler wake reasons, and blocked-to-runnable wakeups.
gui_related: false
gui_classification_reason: "This unit defines retry/remediation lineage preservation rather than visual presentation."
split_recommended: false
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "PSMERA-016"
  - "OSI-414"
  - "OSI-418"
  - "OSI-419"
unblocks: []
acceptance_criteria:
  - "Retry And Remediation Lineage Continuity remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
  - "The shared runtime scheduler packet keeps attempt identity evidence where the provider exposes it, together with failure_class distinctions, origin_failure_event_id and the remediation generation, through provider and A2A normalization."
  - "input_provided, forced remediation, malformed artifact streaming and interruption/resume signals survive normalization, so retry and remediation lineage is not erased."
  - "Scheduler wake reasons and blocked-to-runnable wakeups appear in the normalized packet for the attempt."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: retry_remediation_lineage
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0034"
preserved_exact_tokens:
  - "Retry/Remediation Event Continuity Addendum"
  - "shared runtime scheduler packet"
  - "attempt identity"
  - "failure_class"
  - "input_provided"
  - "forced remediation"
  - "malformed artifact streaming"
  - "interruption/resume signals"
  - "origin_failure_event_id"
  - "remediation generation"
  - "scheduler wake reasons"
  - "blocked-to-runnable wakeups"
  - "A2A/provider normalization does not erase retry/remediation lineage"
  - "deterministically"
negative_constraints: []
preserved_contractrefs: []
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/Executor_Protocol.md"
  - "Plans/Contracts_V0.md"
  - "Plans/storage-plan.md"
```

### PSMERA-022 - Wake Reason Mapping And Continuity

```yaml
plan_unit_id: PSMERA-022
unit_type: runtime_contract
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  Provider/A2A normalized streams must preserve canonical wake reasons and attempt continuity: completion,
  approval/input resolution, auth recovery, startup recovery, watchdog recheck, backoff expiry, remediation
  completion, and replan application map to canonical wake_reason values, while reconnect/observe-only flows
  preserve attempt_id and do not create hidden provider-local retry identity.
gui_related: false
gui_classification_reason: "This unit defines scheduler wake reason mapping rather than visual presentation."
split_recommended: false
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "PSMERA-021"
  - "OSI-411"
  - "OSI-420"
  - "OSI-423"
unblocks: []
acceptance_criteria:
  - "Wake Reason Mapping And Continuity remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
  - "A completion, an approval or input resolution, an auth recovery, a startup recovery, a watchdog recheck, a backoff expiry, a remediation completion and a replan application each map to a canonical wake_reason value."
  - "A reconnect or observe-only flow keeps its attempt_id and creates no provider-local retry identity beside the runtime identity."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: wake_reason_mapping
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0035"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0036"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0037"
preserved_exact_tokens:
  - "Stream Wake and Attempt Continuity Consolidation Addendum"
  - "wake_reason = node_completed"
  - "verification_completed"
  - "approval_resolved"
  - "clarification_resolved"
  - "auth_recovered"
  - "startup_recovered"
  - "watchdog_recheck"
  - "backoff_expired"
  - "remediation_completed"
  - "replan_applied"
  - "Continuity rule"
  - "attempt_id"
  - "reconnect/observe-only flows"
  - "MUST NOT create provider-local retry identity"
negative_constraints:
  - "Reconnect/observe-only flows must not create provider-local retry identity separate from runtime identity."
preserved_contractrefs: []
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/Executor_Protocol.md"
  - "Plans/Contracts_V0.md"
```

### PSMERA-023 - Runtime Attempt Identity Vs Provider Continuity

```yaml
plan_unit_id: PSMERA-023
unit_type: constraint
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  Puppet Master runtime attempt_id is per dispatch; retries, prerequisite resumes, remediation reruns, and
  restore-before-reruns create new runtime attempt_id values, while upstream provider/session continuity
  belongs in provider_attempt_ref? and provider/session IDs must never replace runtime attempt_id.
gui_related: false
gui_classification_reason: "This unit separates runtime attempt identity from provider continuity identifiers rather than visual presentation."
split_recommended: false
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "PSMERA-022"
  - "AI-030"
  - "OSI-418"
  - "OSI-419"
unblocks: []
acceptance_criteria:
  - "Runtime Attempt Identity Vs Provider Continuity remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
  - "Runtime attempt_id is a per-dispatch identity, so a retry, a prerequisite resume, a remediation rerun or a restore-before-rerun produces a new runtime attempt_id."
  - "Upstream provider or session continuity lives in provider_attempt_ref, and a provider session ID is never reused as the runtime attempt_id."
  - "A reconnect within one dispatch stays on the same runtime attempt rather than opening a hidden retry identity."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: runtime_provider_attempt_identity_split
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0038"
preserved_exact_tokens:
  - "Runtime Attempt Identity vs Provider Continuity"
  - "attempt_id"
  - "per-dispatch identity"
  - "retries"
  - "prerequisite resumes"
  - "remediation reruns"
  - "restore-before-reruns"
  - "new runtime `attempt_id`"
  - "provider_attempt_ref?"
  - "provider/session IDs MUST NOT be reused as runtime `attempt_id`"
  - "same runtime attempt"
  - "hidden provider-local retry identity"
negative_constraints:
  - "Provider/session IDs must not be reused as runtime attempt_id."
  - "Reconnect flows must not create hidden provider-local retry identity."
preserved_contractrefs: []
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/Contracts_V0.md"
  - "Plans/storage-plan.md"
```

### PSMERA-024 - Provider-Native Correlation Fields And Approval Scope

```yaml
plan_unit_id: PSMERA-024
unit_type: data_contract
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  OpenCode and A2A session identifiers move to provider-native correlation fields rather than canonical
  thread_id; bridge-only correlation fields, provider_attempt_ref?, and approval_scope_key are preserved
  across permissions, HITL, doom-loop protection, and session approval caching.
gui_related: false
gui_classification_reason: "This unit defines correlation and approval-scope data shape rather than visual presentation."
split_recommended: false
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "PSMERA-003"
  - "PSMERA-023"
  - "CBP-013"
unblocks: []
acceptance_criteria:
  - "Provider-Native Correlation Fields And Approval Scope remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
  - "An OpenCode or A2A session identifier moves to a provider-native correlation field, and canonical thread_id stays the thread key."
  - "approval_scope_key and the bridge-only correlation fields survive permissions, HITL, doom-loop protection and session approval caching, so a cached session approval keeps its scope."
  - "A provider session ID does not replace canonical thread_id in the stored record for the run."
  - "Provider-native correlation preserves the exact approval_scope_key that Permissions derived under PS-113 across permissions, HITL, doom-loop protection and session approval caching; a provider session or bridge correlation field never mints, projects or substitutes for it."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_mapping_drift
reasoning_tier: standard
context_scope: provider_stream_mapping
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: provider_correlation_approval_scope
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0039"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0040"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0041"
preserved_exact_tokens:
  - "Canonical data-shape reconciliation"
  - "Required data shape"
  - "Acceptance carry-through"
  - "OpenCode session IDs"
  - "provider-native correlation fields"
  - "canonical thread_id"
  - "approval_scope_key"
  - "actor/lane/run/account context"
  - "permissions"
  - "HITL"
  - "doom-loop"
  - "session approval caching"
  - "provider_attempt_ref?"
  - "bridge-only correlation fields"
  - "provider/native IDs"
negative_constraints:
  - "Upstream OpenCode/A2A session identifiers must not replace canonical thread_id."
preserved_contractrefs: []
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/Contracts_V0.md"
  - "Plans/human-in-the-loop.md"
  - "Plans/Permissions_System.md"
  - "Plans/Multi-Account.md"
```

### PSMERA-025 - Provider-Stream Continuity Schema Gaps And Stale Routing Dispositions

```yaml
plan_unit_id: PSMERA-025
unit_type: schema_contract
status: accepted
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  Provider-stream continuity recovery uses the versioned ProviderDiagnosticDetailsV1 slot from
  Plans/CLI_Bridged_Providers.md: runtime-scoped diagnostics expose attempt_id, reconnect and observe-only flows
  preserve the same PM attempt_id, retries/remediation/prerequisite resumes/restore-before-reruns create new PM
  attempt_id values, provider_attempt_ref? stores upstream provider/session/task continuity, actor/account/trust/pressure
  values are owner refs, tier_boundary/from_tier/to_tier remain compatibility diagnostic labels only, and page-tab/panel-subview
  remain destination-layer concepts rather than core identity concepts.
gui_related: true
gui_classification_reason: "This unit records schema gaps that affect UI destination-layer routing terms as well as backend stream schema ownership."
split_recommended: true
depends_on:
  - "PDS-003"
  - "PDS-004"
  - "PNC-001"
  - "BPM-004"
  - "PSMERA-008"
  - "PSMERA-023"
  - "PSMERA-024"
  - "AI-030"
  - "AI-039"
unblocks: []
acceptance_criteria:
  - "Provider-Stream Continuity Schema Gaps And Stale Routing Dispositions remains addressable as a fine-grained Provider Stream Mapping PlanUnit."
  - "Runtime-scoped diagnostic mappings expose attempt_id through ProviderDiagnosticDetailsV1."
  - "provider_attempt_ref? is a provider/session continuity reference and never replaces PM runtime attempt_id."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: provider_stream_schema_gap
reasoning_tier: standard
context_scope: provider_stream_deferred_reconciliation
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: provider_stream_continuity_schema_contract
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0042"
preserved_exact_tokens:
  - "P5 provider-stream continuity recovery requirements"
  - "attempt_id"
  - "reserved diagnostic category schemas"
  - "tier_boundary"
  - "from_tier"
  - "to_tier"
  - "provider_attempt_ref?"
  - "actor/role/account/switch/trust signals"
  - "versioning/migration notes"
  - "tier_id-style coordination keys"
  - "legacy/local labels"
  - "node-graph / work-package / feature-seam execution model"
  - "OpenCode"
  - "upstream accounts"
  - "capturable, opaque-but-accepted, or a hard gap"
  - "page-tab"
  - "panel-subview"
  - "destination-layer concepts"
  - "core identity concepts"
negative_constraints:
  - "Interview-phase tier_id-style coordination keys must remain legacy/local labels and must not become canonical ownership or routing keys."
  - "page-tab and panel-subview resolution must remain destination-layer concepts, not core identity concepts."
preserved_contractrefs: []
compatibility_only_notes:
  - "The reserved tier_boundary diagnostic category is compatibility-sensitive and cannot be reconciled by a terminology sweep."
  - "ProviderDiagnosticDetailsV1 is the current versioned owner slot for attempt_id, provider_attempt_ref?, actor/account/trust, and pressure metadata."
stale_retired_dispositions:
  - "tier_boundary/from_tier/to_tier are compatibility diagnostic labels only and do not restore Phase/Task/Subtask/Iteration runtime ownership."
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
  - "Plans/CLI_Bridged_Providers.md"
  - "Plans/Contracts_V0.md"
  - "Plans/storage-plan.md"
  - "Plans/orchestrator-subagent-integration.md"
  - "Plans/human-in-the-loop.md"
  - "Plans/Permissions_System.md"
  - "Plans/Multi-Account.md"
  - "Plans/FinalGUISpec.md"
  - "Plans/UI_Command_Catalog.md"
split_recommendation_reason: "This span intentionally records multiple unresolved schema and routing gaps. It is atomized as a deferred reconciliation unit because owner placement is evidenced but final schema changes require a future owner-doc pass."
```

### PSMERA-001 - Provider Stream Mapping Retired Source-Preserving Bridge

```yaml
plan_unit_id: PSMERA-001
unit_type: compatibility_disposition
status: retired
owner_doc: Plans/Provider_Stream_Mapping_External_Reference_A2A.md
canonical_text: >-
  PSMERA-001 is retired to migration-lineage-only compatibility disposition after Phase 2B batch 160.
  Provider_Stream_Mapping_External_Reference_A2A-S0001 through
  Provider_Stream_Mapping_External_Reference_A2A-S0042 are covered by PSMERA-002 through PSMERA-025 or
  explicit structural/reference/deferred dispositions, and
  Provider_Stream_Mapping_External_Reference_A2A-S0043 through
  Provider_Stream_Mapping_External_Reference_A2A-S0046 are generated structural/audit dispositions. PSMERA-001
  must not re-own or override implementation-facing PlanUnits and must not use source_preserving_planunit
  compile mode.
gui_related: false
gui_classification_reason: "The live retired bridge is migration/audit metadata only; historical GUI-related bridge tokens remain preserved by span_map and coverage_map."
split_recommended: false
depends_on:
  - "PSMERA-002"
  - "PSMERA-003"
  - "PSMERA-004"
  - "PSMERA-005"
  - "PSMERA-006"
  - "PSMERA-007"
  - "PSMERA-008"
  - "PSMERA-009"
  - "PSMERA-010"
  - "PSMERA-011"
  - "PSMERA-012"
  - "PSMERA-013"
  - "PSMERA-014"
  - "PSMERA-015"
  - "PSMERA-016"
  - "PSMERA-017"
  - "PSMERA-018"
  - "PSMERA-019"
  - "PSMERA-020"
  - "PSMERA-021"
  - "PSMERA-022"
  - "PSMERA-023"
  - "PSMERA-024"
  - "PSMERA-025"
unblocks: []
acceptance_criteria:
  - "Generated-tail structural and audit spans remain available for exact-text audit."
  - "Provider_Stream_Mapping_External_Reference_A2A-S0001 through Provider_Stream_Mapping_External_Reference_A2A-S0042 remain mapped to PSMERA-002 through PSMERA-025 or explicit structural/reference/deferred dispositions rather than PSMERA-001."
  - "Provider_Stream_Mapping_External_Reference_A2A-S0043 through Provider_Stream_Mapping_External_Reference_A2A-S0046 are structurally dispositioned as generated tail/audit material."
  - "PSMERA-001 no longer uses node_compile_hint.mode=source_preserving_planunit."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: residual_bridge_overreach
reasoning_tier: standard
context_scope: provider_stream_mapping_retired_bridge
implementation_surfaces:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
node_compile_hint:
  mode: retired_source_preserving_bridge
  create_worknodes: false
source_lineage:
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0043"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0044"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0045"
  - "Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Provider_Stream_Mapping_External_Reference_A2A-S0046"
preserved_exact_tokens:
  - "source_preserving_planunit"
  - "retired_source_preserving_bridge"
  - "Owner / Consumer Map"
  - "PlanUnits"
  - "PSMERA-001 - Provider Stream Mapping — External Reference (A2A Bridge) Source-Preserving PlanUnit"
  - "Provider Stream Mapping Residual Generated-Tail Bridge"
  - "Provider Stream Mapping Retired Source-Preserving Bridge"
  - "Migration Coverage"
  - "Provider_Stream_Mapping_External_Reference_A2A-S0043"
  - "Provider_Stream_Mapping_External_Reference_A2A-S0046"
negative_constraints:
  - "PSMERA-001 must not provide product implementation coverage for Provider_Stream_Mapping_External_Reference_A2A-S0001 through Provider_Stream_Mapping_External_Reference_A2A-S0042."
  - "PSMERA-001 must not override PSMERA-002 through PSMERA-025 or structural/reference/deferred dispositions."
  - "PSMERA-001 must not use source_preserving_planunit compile mode after Phase 2B batch 160."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md"
compatibility_only_notes:
  - "The retired bridge remains only as migration-lineage compatibility metadata; historical ContractRefs, negative constraints, compatibility notes, and stale/retired evidence remain preserved in span_map and coverage_map."
stale_retired_dispositions:
  - "source_preserving_bridge_retired"
owner_hints:
  - "Plans/Provider_Stream_Mapping_External_Reference_A2A.md"
```
