# Shard 013: PlanUnits

Source: `Plans/Media_Generation_and_Capabilities.md`

Source lines: L1194-L6374

Source SHA256: `78bd0d23abaac26fc8d5eb273ea44bbd097520c33122dd7f2ed2f60d1eaaec9a`

---

## PlanUnits

### MGAC-002 - Media SSOT Purpose And Naming

```yaml
plan_unit_id: MGAC-002
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: The media-generation and capabilities document is the canonical SSOT for capability behavior, media generation, natural-language slot extraction, and media UI/UX, with the platform name fixed as Puppet Master and older naming referred to only as legacy naming without quoting it.
gui_related: true
gui_classification_reason: The unit defines user-visible media, capability picker, GUI copy, artifact display, or interaction behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-002 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: media_ssot_purpose_and_naming
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0001
preserved_exact_tokens:
- Media Generation and Capabilities (Canonical SSOT)
- PUPPET MASTER -- MEDIA GENERATION AND CAPABILITIES SSOT
- Purpose
- Single source of truth
- natural-language slot extraction grammar
- media UI/UX behavior
- ABSOLUTE NAMING RULE
- Puppet Master
- legacy naming
- do not quote it
negative_constraints:
- Older naming may be referred to only as legacy naming and must not be quoted.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
```

### MGAC-003 - Media Owner Scope And DRY Anchoring

```yaml
plan_unit_id: MGAC-003
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: This document is the single canonical source for the Puppet Master capability system, media.generate contract, deterministic slot grammar, and capability picker UI/UX; other plan docs must reference anchors instead of restating rules.
gui_related: true
gui_classification_reason: The unit defines user-visible media, capability picker, GUI copy, artifact display, or interaction behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-003 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: media_owner_scope_and_dry_anchoring
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0002
preserved_exact_tokens:
- single canonical source of truth
- capability system
- capabilities.get
- media generation contract
- media.generate
- natural-language slot extraction grammar
- UI/UX behavior
- capability picker dropdown
- MUST reference this document by anchor
- Plans/Media_Generation_and_Capabilities.md#CAPABILITY-SYSTEM
negative_constraints:
- Other plan documents must reference this document by anchor rather than restating capability or media-generation rules.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md'
```

### MGAC-004 - Capabilities Get Internal Tool

```yaml
plan_unit_id: MGAC-004
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: >-
  capabilities.get returns all currently available Puppet Master capabilities, including media and provider/tool capabilities,
  with enablement status, machine-readable disabled reasons, and setup hints. If the current runtime registry snapshot
  cannot be read or built, it returns a structured tool error with is_error true, error_code backend_unavailable, and a message.
  The same code is preserved in the normalized error referenced by ToolTurnSettlement.error_ref, with a
  ToolRecoveryEnvelope with status unavailable. The recovery mapping for specific snapshot read or build failures
  uses ToolRecoveryEnvelope's failure_class as
  Plans/Tools.md §3.5.0A and Executor_Protocol.md §7.1 type it, one owner-set closed class, together with retryable
  and the ToolTurnSettlement settlement_state, over the closed storage_io_class of Plans/storage-plan.md#SP-238: a
  read that meets the redb transient-busy state consumes Storage's own budget inside the read, exactly one retry of
  the same read after 250 ms, and an interrupted read consumes Storage's own budget inside the read, at most three
  immediate adapter attempts, so those retries create no new Executor attempt (Executor_Protocol.md: storage retry
  evidence always retains the same actual Executor attempt); whether each one also takes a new tool attempt_id has
  provenance: gap; gap_note: Tools §3.5.0A gives every retry a new attempt_id and names no case for adapter retries
  inside one Storage read. Only the read's final result is what
  the tool maps: a read that recovers inside that budget returns the snapshot and no failure reaches the envelope,
  while an exhausted budget is observed as failure_class storage_io carrying the final storage_io_class with no
  retry authority left, so the tool maps retryable false, and which settlement_state that exhausted outcome
  settles has provenance: gap; gap_note: no owner selects it, because Plans/storage-plan.md#SP-238 and
  Executor_Protocol.md §7.1 give the retry budget to Storage inside the same syscall and keep the Executor on the
  same attempt, and Tools §3.5.0A creates a new attempt only for a separately admitted tool retry. Every other
  storage_io_class read failure is likewise non-retryable at the tool level and carries the same settlement_state
  gap. A missing snapshot because no build has run, or a build that fails on
  invalid registry content, is not retryable as a read and is not a failure_class at all: §7.1 keeps validation
  blockers as blocked reason codes and fails an unclassified value closed as blocked_reason_code validation_blocked
  until its owner extends the enum, so this case carries retryable false, its ToolTurnSettlement settlement_state has
  provenance: gap; gap_note: no owner names the settlement_state for a validation blocker, and the value its failure_class field carries has provenance: gap; gap_note: §7.1's closed failure_class set has
  no validation-blocker member and the envelope typed in Plans/Tools.md §3.5.0A has no blocked_reason_code field, so
  the typed carrier for validation_blocked on one tool attempt is still needed. Tools §3.5.0A governs automatic retry.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-004 instead of broad MGAC-001 source-preserving coverage.
- A readable current snapshot returns the capabilities array including disabled entries. An unreadable or unbuildable snapshot returns backend_unavailable via the same tool call and emits failure telemetry under MGAC-013.
- The failed attempt's ToolTurnSettlement.error_ref resolves to the error carrying backend_unavailable and the
  ToolRecoveryEnvelope carrying unavailable status.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: capabilities_get_internal_tool
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0005
preserved_exact_tokens:
- capabilities.get
- internal tool
- full set of capabilities
- currently available
- all capabilities
- media capabilities
- provider/tool capabilities
- enablement status
- machine-readable disabled reason
- setup hints
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ContractName:Plans/Tools.md'
```

### MGAC-005 - Capabilities Get Response Shape

```yaml
plan_unit_id: MGAC-005
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: The capabilities.get response is a capabilities array whose entries carry id, category, enabled_on_instance, usable_now, blocked_reason, disabled_reason, and setup_hint fields, plus the remaining caller-scoped CV-294 fields where applicable, including media.image/media.video examples and route-specific NOT_CONFIGURED setup guidance.
gui_related: true
gui_classification_reason: The unit defines user-visible media, capability picker, GUI copy, artifact display, or interaction behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-005 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: capabilities_get_response_shape
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0006
preserved_exact_tokens:
- capabilities
- media.image
- media.video
- category
- media
- provider_tool
- enabled
- disabled_reason
- setup_hint
- NOT_CONFIGURED
- Configure Gemini access in Settings -> Authentication.
- id (string, required)
- enabled (bool, required)
- disabled_reason (string | null, required)
negative_constraints: []
compatibility_only_notes:
- The exact phrase "Configure Gemini access in Settings -> Authentication." is retained only as an old example token; active setup hints are route/provider specific.
stale_retired_dispositions:
- Gemini-default setup copy is retired by MGAC-094 through MGAC-097.
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ContractName:Plans/Contracts_V0.md'
```

### MGAC-006 - Capability Disabled Reason Enum

```yaml
plan_unit_id: MGAC-006
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Capability disabled_reason values are exactly NOT_CONFIGURED, MODEL_UNAVAILABLE, ADMIN_DISABLED, BACKEND_UNSUPPORTED, RATE_LIMITED, and QUOTA_EXCEEDED, and implementations must use exactly those strings.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-006 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: capability_disabled_reason_enum
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0007
preserved_exact_tokens:
- NOT_CONFIGURED
- MODEL_UNAVAILABLE
- ADMIN_DISABLED
- BACKEND_UNSUPPORTED
- RATE_LIMITED
- QUOTA_EXCEEDED
- canonical enum
- Implementations MUST use exactly these strings
negative_constraints:
- Implementations MUST use exactly the canonical disabled-reason strings.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, PolicyRule:Decision_Policy.md§2'
```

### MGAC-007 - Disabled Reason Precedence

```yaml
plan_unit_id: MGAC-007
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: When multiple section 1.3 disabled causes apply, capabilities.get returns exactly one disabled_reason using the deterministic precedence BACKEND_UNSUPPORTED, NOT_CONFIGURED, RATE_LIMITED, QUOTA_EXCEEDED, ADMIN_DISABLED, then MODEL_UNAVAILABLE.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-007 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: disabled_reason_precedence
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0008
preserved_exact_tokens:
- Disabled-reason evaluation precedence
- exactly one `disabled_reason`
- highest to lowest
- BACKEND_UNSUPPORTED
- NOT_CONFIGURED
- RATE_LIMITED
- QUOTA_EXCEEDED
- ADMIN_DISABLED
- MODEL_UNAVAILABLE
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, PolicyRule:Decision_Policy.md§2'
```

### MGAC-008 - Media Capability IDs

```yaml
plan_unit_id: MGAC-008
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Media capabilities include media.image, media.video, media.tts, and media.music with descriptions for image generation, video generation, text-to-speech, and music/audio generation.
gui_related: true
gui_classification_reason: The unit defines user-visible media, capability picker, GUI copy, artifact display, or interaction behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-008 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: media_capability_ids
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0009
preserved_exact_tokens:
- Media capabilities
- media.image
- Image generation
- media.video
- Video generation
- media.tts
- Text-to-speech synthesis
- media.music
- Music/audio generation
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ContractName:Plans/Tools.md'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-009 - Provider Tool Capability Category

```yaml
plan_unit_id: MGAC-009
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: The provider_tool category is the umbrella for all non-media Puppet Master tool capabilities, including registered provider-exposed tools and internal tools, reported with the same caller-scoped enabled_on_instance, usable_now, blocked_reason, disabled_reason, and setup_hint shape using tool-registry conventions.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-009 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: provider_tool_capability_category
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0009
preserved_exact_tokens:
- Provider tool capabilities
- provider_tool
- umbrella bucket
- non-media tool capabilities
- registered provider-exposed tools
- OpenCode tools
- existing internal tools
- read/grep/write/task
- enabled
- disabled_reason
- setup_hint
- Tool IDs follow existing tool-registry conventions
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ContractName:Plans/Tools.md'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-010 - Persona Capability Inquiry Rule

```yaml
plan_unit_id: MGAC-010
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Assistant, Interviewer, and PRD Builder workflows must call capabilities.get when users ask about available capabilities, features, or what Puppet Master can do, so answers reflect real-time enabled state, reasons, and setup guidance.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-010 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: persona_capability_inquiry_rule
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0010
preserved_exact_tokens:
- Assistant
- Interviewer
- MUST call `capabilities.get`
- available capabilities
- features
- what Puppet Master can do
- Requirements Doc Builder
- accurate, real-time answer
- what is enabled and what is not
- reasons and setup guidance
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- Requirements Doc Builder is retained here only as a legacy source token for the former workflow; current product prose uses PRD Builder.
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ContractName:Plans/Personas.md, ContractName:Plans/chain-wizard-flexibility.md'
```

### MGAC-011 - Runtime Registry Snapshot Merge

```yaml
plan_unit_id: MGAC-011
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: capabilities.get is computed from the current runtime registry snapshot by merging built-in internal tools, enabled healthy MCP-discovered tools, provider-exposed active-backend tools, and media capabilities evaluated through the disabled-reason and media routing rules.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-011 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: runtime_registry_snapshot_merge
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0011
preserved_exact_tokens:
- current runtime registry snapshot
- built-in internal tools
- canonical tool registry
- currently enabled MCP-discovered tools
- server/provider bridge is healthy
- provider-exposed tools
- active backend
- media capabilities
- §§1.3–1.5
- §2.4
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ContractName:Plans/Tools.md, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-012 - Runtime Derived No Stale Capability Cache

```yaml
plan_unit_id: MGAC-012
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Capability state is runtime-derived rather than a separately persisted database; Settings saves, provider switches, MCP adapter refreshes, and Doctor or preflight remediation invalidate the previous snapshot and force recomputation on the next call.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-012 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A Settings save, a provider switch, an MCP adapter refresh or a Doctor or preflight remediation invalidates the previous capability snapshot."
- "The next capabilities.get call recomputes from live state and does not rely on stale cached enablement."
- "Capability state stays runtime-derived and is never a separately persisted capability database."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: runtime_derived_no_stale_capability_cache
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0011
preserved_exact_tokens:
- runtime-derived
- not a separately persisted capability database
- Settings save
- provider switch
- MCP adapter refresh
- Doctor/preflight remediation
- invalidates the previous snapshot
- next `capabilities.get` call MUST recompute
- MUST NOT rely on stale cached enablement
negative_constraints:
- Capability state must not become a separately persisted capability database.
- The next capabilities.get call MUST recompute from live state and MUST NOT rely on stale cached enablement.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ContractName:Plans/Tools.md, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-013 - Capability Tool Telemetry

```yaml
plan_unit_id: MGAC-013
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: capabilities.get uses the standard tool event pipeline and emits canonical tool telemetry with tool_name capabilities.get, latency, and success/failure rather than defining a separate persistent capability-state event stream.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-013 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: capability_tool_telemetry
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0012
preserved_exact_tokens:
- standard tool event pipeline
- Plans/Contracts_V0.md
- Plans/Tools.md
- does **not** define a separate persistent capability-state event stream
- canonical tool telemetry
- tool_name = "capabilities.get"
- latency
- success/failure
negative_constraints:
- capabilities.get must not define a separate persistent capability-state event stream.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Tools.md'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-014 - Capability Availability Refresh Visibility

```yaml
plan_unit_id: MGAC-014
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Settings or provider state changes become visible on the next capabilities.get invocation or UI refresh instead of through a dedicated durable capability changed event.
gui_related: true
gui_classification_reason: The unit defines user-visible media, capability picker, GUI copy, artifact display, or interaction behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-014 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: capability_availability_refresh_visibility
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0012
preserved_exact_tokens:
- settings or provider state changes
- alter capability availability
- visible on the **next** invocation
- UI refresh
- rather than through a dedicated durable "capability changed" event
negative_constraints:
- Capability availability changes are not reported through a dedicated durable capability-changed event.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Tools.md'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-015 - Media Generate Internal Tool

```yaml
plan_unit_id: MGAC-015
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: media.generate is the uniform internal tool for all media generation and accepts a structured request envelope that returns generated media output or an error.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-015 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: media_generate_internal_tool
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0014
preserved_exact_tokens:
- media.generate
- uniform internal tool
- all media generation
- structured request envelope
- returns media output or an error
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, ContractName:Plans/Tools.md'
```

### MGAC-016 - Media Generate Request Envelope

```yaml
plan_unit_id: MGAC-016
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: The media.generate request envelope includes kind, prompt, model_override, count, aspect_ratio, size, resolution, duration, format, voice, bpm, seed, negative_prompt, and quality with required fields, media kind values, and safe defaults. Section 2.2 also lists the optional multimodal inputs and the internal-only route_verification_probe.
gui_related: true
gui_classification_reason: The unit defines user-visible media, capability picker, GUI copy, artifact display, or interaction behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-016 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: media_generate_request_envelope
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0015
preserved_exact_tokens:
- kind
- prompt
- model_override
- count
- aspect_ratio
- size
- resolution
- duration
- format
- voice
- bpm
- seed
- negative_prompt
- quality
- image
- video
- tts
- music
- draft
- standard
- high
- default 1
- safe max, default 8
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, PolicyRule:Decision_Policy.md§2'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-017 - Size Resolution Normalization

```yaml
plan_unit_id: MGAC-017
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Deterministic size and resolution normalization maps size_px, size_k, and vres by media kind, keeps image size_k/size_px authoritative over vres, keeps video vres authoritative for resolution, and uses last-match-wins within the same keyed family.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-017 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: size_resolution_normalization
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0015
preserved_exact_tokens:
- Deterministic `size` / `resolution` normalization
- kind=image
- size_px
- size
- resolution
- size_k
- 2k -> 2048
- 4k -> 4096
- 8k -> 8192
- kind=video
- vres
- 720p
- 1080p
- 1440p
- 2160p
- 4k
- Conflict rule
- last match wins
negative_constraints:
- For image prompts, size_k/size_px controls are authoritative over vres; for video prompts, vres is authoritative for resolution.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, PolicyRule:Decision_Policy.md§2'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-018 - Ephemeral Model Override Resolution

```yaml
plan_unit_id: MGAC-018
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: model_override applies only to the current media.generate invocation, does not change persistent Settings, and resolves by alias mapping, exact model ID, exact displayName case-insensitively, or MODEL_UNAVAILABLE.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-018 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ephemeral_model_override_resolution
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0016
preserved_exact_tokens:
- model_override
- single generation request
- without changing the persistent model configured in Settings
- ephemeral
- current `media.generate` invocation
- Alias mapping
- Exact model ID
- Exact displayName
- case-insensitive
- MODEL_UNAVAILABLE
negative_constraints:
- model_override MUST NOT change the persistent model in Settings.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, ContractName:Plans/Models_System.md#MODEL-ID'
```

### MGAC-019 - Cursor Backend Routing

```yaml
plan_unit_id: MGAC-019
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Cursor image generation is route-specific. Cursor image-input/API-key proof does not by itself prove product-native image generation; Cursor image output requires a verified generated-media route, while unsupported Cursor media kinds are disabled with BACKEND_UNSUPPORTED or route-specific unavailable state.
gui_related: true
gui_classification_reason: The unit defines user-visible media, capability picker, GUI copy, artifact display, or interaction behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-019 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "An ordinary image request pinned to Cursor cannot use an unverified output route, even when image input or API-key access has been demonstrated."
- "With Cursor active and a readable current snapshot, capabilities.get includes the image, video, TTS and music rows. For a kind whose only applicable route belongs to Cursor and has route_unverified, the capability is disabled and its single public disabled_reason is BACKEND_UNSUPPORTED."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: cursor_media_route_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: cursor_backend_route_specific_media
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0017
preserved_exact_tokens:
- Cursor
- special-case backend
- Cursor-native image generation
- kind=image
- video
- tts
- music
- 'disabled_reason: BACKEND_UNSUPPORTED'
- ToolID:capabilities.get
- ToolID:media.generate
negative_constraints: []
compatibility_only_notes:
- The exact phrase "Cursor-native image generation" is retained only as retired/source-lineage until a later owner contract proves product-native Cursor generation.
stale_retired_dispositions:
- Cursor image-input support must not be treated as generated-image output support.
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, ContractName:Plans/CLI_Bridged_Providers.md, PolicyRule:Decision_Policy.md§2'
- 'ContractRef: ToolID:capabilities.get, ToolID:media.generate, ContractName:Plans/usage-feature.md'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-020 - Gemini Media Mode Cleanup

```yaml
plan_unit_id: MGAC-020
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Media routing follows concrete provider/model route capability fields, not a Gemini-default non-Cursor model. Legacy shorthand for key-backed Gemini, mixed-account Gemini, key-exception-only media, and non-Cursor Gemini-default routing is obsolete; each request evaluates concrete provider entry, auth family, billing/quota plane, account/profile, generated_media_routes[], and capability path.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-020 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "For a media request, route eligibility depends on the concrete provider/model entry, auth family, billing or quota plane, account or profile, generated_media_routes and capability path. Sharing a provider label does not establish eligibility."
- "Gemini CLI is absent from active media routing, and a non-Cursor request does not acquire a Gemini Direct default solely because it is non-Cursor."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_route_taxonomy_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: media_route_taxonomy_cleanup
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0017
- pldg-20260624-001-provider-updates:atom-0141
preserved_exact_tokens:
- Stale-canon cleanup
- key-backed
- mixed-account
- key-exception
- obsolete
- Gemini Direct (`gemini`)
- direct, key-only, API-key-backed provider entry
- Gemini CLI (`gemini_cli`)
- OAuth
- API-key
- Google/Vertex credential account rows
- requested/effective provider entry
- auth family
- billing/quota plane
- account/profile
- capability path
negative_constraints:
- Gemini media routing must not collapse into stale key-backed, mixed-account, or key-exception-only shorthand.
compatibility_only_notes:
- Legacy shorthand for non-Cursor Gemini media is obsolete; current routing is provider/model generated_media_routes[].
stale_retired_dispositions:
- Stale-canon cleanup retires key-backed, mixed-account, key-exception-only, and Gemini-default media wording.
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Multi-Account.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-021 - Gemini Usage Account Plan Labels

```yaml
plan_unit_id: MGAC-021
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Gemini quota, usage, and account/plan UI labels are mode-dependent and imported from Multi-Account and usage-feature instead of inventing a parallel media bucket.
gui_related: true
gui_classification_reason: The unit defines user-visible media, capability picker, GUI copy, artifact display, or interaction behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-021 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: gemini_usage_account_plan_labels
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0017
preserved_exact_tokens:
- Quota/usage tools
- account/plan UI
- mode-dependent
- API-key-derived or estimated usage
- project attribution
- Gemini quota
- authoritative quota semantics
- CLI API-key
- Google/Vertex rows
- source-qualified labels
- capability picker
- Plans/Multi-Account.md
- Plans/usage-feature.md
negative_constraints:
- UI must not invent a parallel media-local account/plan or usage bucket.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Multi-Account.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-022 - Media Shared Runtime Routing Snapshot

```yaml
plan_unit_id: MGAC-022
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: >-
  Media routing resolves provider/runtime, auth family, concrete media-capable runtime surface, and
  requested/effective runtime snapshot through the product-wide shared runtime identity model, not
  feature-local runtime-state fields. Enabled image/video/tts/music generation uses the one per-kind
  model/depth row in Settings > Models, with concrete route eligibility, This project then Everywhere and
  no route until chosen; a per-request model_override retains priority and changes no default. Reading
  pictures names the first bridge route; automatic further fallback remains MS-116 policy/disclosure
  gated, with no separately saved backup. Former provider-only or backup-only scalar values are
  compatibility reads requiring review rather than an inferred model or silently repurposed primary.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-022 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "For an enabled media kind with different eligible Project and Everywhere choices and no request override, the Project's concrete model/depth choice supplies the default. Selecting the row alone does not enable generation, and with no model or route chosen at either offered level the row supplies no route."
- "On an otherwise admitted request, a valid model_override selecting a different eligible model takes precedence for that request and leaves the configured default unchanged."
- "The generation request’s requested and effective runtime identity comes from the shared runtime snapshot. The media feature defines no shadow account, provider, retry, switch or audit identity fields."
- "When a legacy provider-only or backup-only scalar names a former provider or backup, it is shown for review and supplies neither an inferred model nor a silently selected primary route."
- "When Reading pictures would fall back to an otherwise eligible second route, disable fallback policy permission while destination disclosure is granted, then grant policy permission while withholding destination disclosure. In both cases the second destination receives no image."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: media_shared_runtime_routing_snapshot
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0017
preserved_exact_tokens:
- Required routing order
- requested provider/runtime surface
- requested/effective auth family
- eligible account or profile set
- concrete runtime surface
- requested/effective runtime snapshot
- product-wide shared runtime identity model
- one canonical truth
- /history/debugging
- /retry/account-switch
negative_constraints:
- Media generation must not define feature-local shadow fields for account, provider, retry, switch, or audit identity.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Multi-Account.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-023 - Retired Gemini CLI Nanobanana Media Route Lineage

```yaml
plan_unit_id: MGAC-023
unit_type: compatibility_disposition
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Gemini CLI Nanobanana media route vocabulary is retired and retained only as source-lineage. Active media
  routing must use concrete provider/model generated_media_routes[] such as Gemini Direct where verified, OpenAI/Codex,
  OpenAI API-key routes, and MiniMax Image-01. PM must not install Nanobanana or create PM-managed Gemini CLI media roots.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-023 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: retired_gemini_cli_nanobanana_resurrection
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: retired_gemini_cli_nanobanana_media_route
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0017
- pldg-20260624-001-provider-updates:atom-0141
preserved_exact_tokens:
- Gemini Direct media
- key-only/API-key-backed
- Gemini CLI media
- required helper path
- nanobanana
- PM-managed Gemini CLI account root
- image-preview models
- NANOBANANA_API_KEY
- OAuth- or Vertex-backed
- media_partial
- media_unavailable
- /version
- restart-required state
- /disclosure
- /capability
- family pooling
- requested/effective runtime disclosure
negative_constraints:
- Do not implement Gemini CLI media as an active generated-media route.
- Do not install or update Nanobanana as an active PM installable.
- Do not inject NANOBANANA_API_KEY for active media routing.
- Do not silently fall back from retired Gemini CLI media to Gemini Direct without requested/effective route disclosure.
compatibility_only_notes:
- OAuth-only or Vertex-backed Gemini CLI media states are retained only as retired source-lineage.
stale_retired_dispositions:
- Gemini CLI Nanobanana media route is retired by provider-update ledger pldg-20260624-001-provider-updates.
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Multi-Account.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-024 - Media Storage Usage Audit Boundaries

```yaml
plan_unit_id: MGAC-024
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Media records consume usage, storage, seglog, receipt, redb, event-sourced, route, runtime, attempt, and receipt-based owners without treating active-git-operations files, active-agents flat files, resume_url, or tier_id as stronger canonical truth.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-024 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: media_storage_usage_audit_boundaries
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0017
preserved_exact_tokens:
- usage_event_ref
- single scope-precedence envelope
- .puppet-master/state/active-git-operations.json
- storage-plan
- seglog
- /receipts
- active-agents.json
- active-agents flat files
- /redb
- event-sourced stores
- resume_url
- Run_Graph_View.md
- Orchestrator_Page.md
- tier_id
- /runtime
- /receipt-based
negative_constraints:
- Media audit links must not treat active-git-operations files as canonical audit.
- Active-agents flat files are compatibility inputs only, not durable execution state truth.
- tier_id is compatibility context rather than media usage or identity truth.
compatibility_only_notes:
- active-agents flat files and tier_id are compatibility inputs/context only.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Multi-Account.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-025 - Media Side Effect Target And Envelope

```yaml
plan_unit_id: MGAC-025
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Media operational identity remains side-effect and target truth, project/lane/worktree/thread/request identity must disambiguate concurrent media work, and media generation records explicitly name request, runtime, usage, route, artifact, and recovery fields rather than relying on underspecified shared envelope prose.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-025 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Two media generations started from different worktrees carry separate project, lane, worktree, thread and request identity, so one record cannot be read as the other's target."
- "A media generation record names request, runtime, usage, route, artifact and recovery fields explicitly rather than relying on shared envelope prose."
- "Provider and account identity in a media record stays shared-runtime truth while the side-effect target identity is recorded separately from it."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: media_side_effect_target_and_envelope
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0017
preserved_exact_tokens:
- orchestrator-subagent-integration
- canonical execution-unit refs
- /decomposition
- Provider/account identity
- shared-runtime truth
- side-effect and `/target` truth
- Execution-core docs
- multi-project
- lane-based orchestration
- /worktree/thread
- project, lane, worktree, thread, and request identity
- common envelope contract
- request, runtime, usage, route, artifact, and recovery fields
negative_constraints:
- Media records cannot assume one active worktree/thread context.
- The common envelope contract is not optional.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Multi-Account.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-026 - Media Generate Success Response

```yaml
plan_unit_id: MGAC-026
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Successful media.generate responses include success, request_id, kind, an engine route identity object with provider_entry_id, media_route_id, and generated_media_route_id when output is matched, artifacts, canonical UsageRecord bridge usage, and error fields with artifact metadata, usage_event_ref, UsageRecord identity, source_class/source_confidence/source_authority, settlement and cost status, UF-085 token buckets, counting_semantics, cost_microdollars or provider minor-unit costs, and media-specific media_units that are not token totals. Every success also carries input_settlement, null for a request with no input refs.
gui_related: true
gui_classification_reason: The unit defines user-visible media, capability picker, GUI copy, artifact display, or interaction behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-026 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: media_generate_success_response
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0018
preserved_exact_tokens:
- success
- request_id
- req_20260301_a1b2c3d4
- kind
- engine
- provider_entry_id
- media_route_id
- generated_media_route_id
- artifacts
- artifact_id
- mime
- artifact://media
- sha256
- bytes
- meta
- model_used
- seed
- generation_time_ms
- usage
- usage_record_id
- usage_event_ref
- source_class
- source_confidence
- source_authority
- settlement_status
- cost_status
- cost_microdollars
- input_total
- input_non_cached
- cache_read
- cache_write
- cache_write_1h
- cache_write_ttl
- output_total
- output_visible
- reasoning
- thoughts
- provider_total
- context_estimate
- counting_semantics
- media_units
negative_constraints:
- Active response schemas MUST NOT constrain media route identity to a fixed `gemini_api`/`cursor_native` enum.
- Active media response or manifest schemas MUST NOT preserve `cost_is_estimate`, `input_tokens`, or `output_tokens` as accounting/display authority after provider import mapping.
- "`media_units` MUST remain media-specific quantity and must not be used as a token total or UsageRecord replacement."
compatibility_only_notes:
- The older `engine.backend` field name is source-lineage vocabulary only; active generated-media responses use the engine route identity object.
- Older `cost_is_estimate`, `input_tokens`, and `output_tokens` names are compatibility/import aliases only and normalize to `cost_status`, `input_total`, `output_total`, canonical source/settlement fields, and UsageRecord identity before persistence, GUI display, rollups, or accounting checks.
stale_retired_dispositions:
- '`engine.backend`, `gemini_api`, and `cursor_native` are preserved only as stale/source-lineage terms from the older response schema and are not active route taxonomy.'
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/usage-feature.md, ContractName:Plans/Architecture_Invariants.md'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-027 - Artifact Manifest Layout And Write Ordering

```yaml
plan_unit_id: MGAC-027
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Generated media outputs are stored as BLAKE3-addressed payloads in append-only pack files and referenced from the seglog result record, which includes schema_version, request_id, kind, engine, generated_at_utc, artifacts, input_settlement, and usage (SP-337, SP-336); payload bytes are made durable before the referencing record is acknowledged, hashes come from the final bytes, and no per-request directory, manifest.json file or inline data_uri is required or returned.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-027 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A generated media payload's bytes are durable before the seglog result record that references them is acknowledged."
- "A failed or partial request leaves no result record claiming success for a missing payload."
- "For a successfully stored output, the artifact reference resolves to the BLAKE3-addressed payload, and the artifact hash matches the final bytes."
- "Generation creates no per-request directory or manifest.json file and returns no inline data_uri."
- "For successful generation with usage available, the seglog result includes schema_version, request_id, kind, engine, generated_at_utc, artifacts, input_settlement and usage."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: artifact_manifest_layout_and_write_ordering
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0018
preserved_exact_tokens:
- Deterministic artifact layout
- .puppet-master/artifacts/media/<request_id>/output_000.<ext>
- manifest.json
- schema_version
- generated_at_utc
- artifacts[]
- usage
- write artifact files first
- compute hashes/bytes from the final bytes on disk
- only then write `manifest.json`
- MUST NOT leave a manifest claiming success
- No inline `data_uri`
negative_constraints:
- Implementations MUST make payload bytes durable before the result record that references them is acknowledged.
- A failed or partial request MUST NOT leave a result record claiming success for missing payloads.
- No inline data_uri is returned.
compatibility_only_notes: []
stale_retired_dispositions:
- 'Amended 2026-10-31 (DL-270, SP-337, SP-336): the request directory .puppet-master/artifacts/media/<request_id>/output_000.<ext> and the per-request manifest.json are retired as live files. The former rule was "write artifact files first", "compute hashes/bytes from the final bytes on disk" and "only then write `manifest.json`", with "MUST NOT leave a manifest claiming success" for missing artifacts; the same guard now applies to the seglog result record.'
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, SchemaID:pm.media.generate.result.v1, Primitive:ArtifactStore'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-028 - Generation Supersession Record

```yaml
plan_unit_id: MGAC-028
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: When remediation or graph generation supersedes a media attempt, the result records old generation, new generation, invalidated paths, new paths, surviving rejoined paths, and concern, promotion/recovery, or recovery implications so final state is visible without diffing addenda.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-028 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "When a remediation or graph generation supersedes a media attempt, the result records the old generation and the new generation."
- "The supersession record lists the invalidated paths, the new paths and the surviving rejoined paths."
- "The record states the concern, promotion/recovery or recovery implications, so the final state is readable without diffing addenda."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: generation_supersession_record
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0018
preserved_exact_tokens:
- Generation supersession record
- old generation
- new generation
- invalidated path refs
- new path refs
- surviving `/rejoined` path refs
- resulting concern
- /promotion/recovery
- recovery implications
- without diffing addenda
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, SchemaID:pm.media.generate.result.v1, Primitive:ArtifactStore'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-029 - Concurrent Request Isolation

```yaml
plan_unit_id: MGAC-029
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Concurrent media.generate calls are allowed only when each uses its own request_id, no request writes into another request's result record or payload refs, and retry behavior allocates a new request_id rather than mutating a prior result record; identical output bytes are stored once and reference-counted by the payload store (SP-337).
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-029 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Concurrent media.generate calls run only when each call carries its own request_id."
- "One request does not write into another request's result record or payload refs."
- "A retry allocates a new request_id instead of mutating the previous result record in place."
- "Identical output bytes are stored once and reference-counted by the payload store."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: concurrent_request_isolation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0018
preserved_exact_tokens:
- Concurrent requests
- Multiple `media.generate` calls
- own `request_id` directory
- No request may append into another request's directory
- Retry behavior MUST allocate a new `request_id`
- rather than mutating a previous manifest in place
negative_constraints:
- Retries must allocate a new request_id and must not mutate a previous result record in place.
compatibility_only_notes: []
stale_retired_dispositions:
- 'Amended 2026-10-31 (DL-270, SP-337): per-request directories are retired. The former wording was "own `request_id` directory", "No request may append into another request''s directory" and "rather than mutating a previous manifest in place"; isolation is now by request_id and payload refs.'
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, Primitive:ArtifactStore'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-030 - Failure Response And Cursor Error

```yaml
plan_unit_id: MGAC-030
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Failure responses return success false with empty artifacts, null usage, and error code/message. Cursor generated-media output requires a verified generated-media route; Cursor image-input proof or other provider credentials do not make Cursor image generation available. Unsupported Cursor video, tts, and music return BACKEND_UNSUPPORTED or route-specific unavailable states. Every failure carries engine and input_settlement as specified in section 2.5, with engine null when no effective route was selected.
gui_related: true
gui_classification_reason: The unit defines user-visible media, capability picker, GUI copy, artifact display, or interaction behavior.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-030 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "When media.generate fails before selecting a route in a request with no input references, the response reports success false, empty artifacts, null usage and an error with both code and message."
- "An ordinary request pinned to an unverified Cursor image route produces no artifact on that route, even with valid credentials for another provider. If an authorized switch does produce an image, requested/effective routing identifies the actual provider."
- "For an otherwise valid ordinary media.generate request pinned to Cursor video, with the active route marked unsupported and no authorized switch, the failure reports BACKEND_UNSUPPORTED in error.code."
- "A media.generate failure response includes engine and input_settlement. If no effective route was selected, engine is null, and if the input list is empty, input_settlement is null."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: failure_response_and_route_specific_cursor_error
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0018
preserved_exact_tokens:
- On failure
- 'success: false'
- 'artifacts: []'
- 'usage: null'
- error
- code
- message
- eligible media generation provider route
- Settings -> Providers
- route-specific Cursor availability
- provider_entry_id
- media_route_id
- kind=image
- without requiring unrelated provider credentials
- video
- tts
- music
- error.code = "BACKEND_UNSUPPORTED"
negative_constraints:
- Cursor image generation MUST NOT be inferred from image-input proof, API-key proof, or unrelated provider credentials.
compatibility_only_notes:
- Older `engine.backend = "cursor_native"` wording is source-lineage vocabulary only; active failures identify the resolved provider/media route. A failure before any effective route is selected carries a null `engine` instead (§2.5).
stale_retired_dispositions:
- '"This feature requires Gemini access" and `engine.backend = "cursor_native"` are stale examples from the prior Gemini/Cursor split and are not active user-facing copy.'
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, Primitive:ArtifactStore'
split_recommendation_reason: The source span contains multiple separable media/capability concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-031 - Stable Media Error Codes

```yaml
plan_unit_id: MGAC-031
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: media.generate error.code must be exactly one of the nine canonical stable codes and implementations must not invent ad-hoc code strings.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-031 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: stable_media_error_codes
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0019
preserved_exact_tokens:
- Stable error codes
- error.code
- NOT_CONFIGURED
- MODEL_UNAVAILABLE
- RATE_LIMITED
- QUOTA_EXCEEDED
- BACKEND_UNSUPPORTED
- ADMIN_DISABLED
- INVALID_REQUEST
- PROVIDER_ERROR
- INTERNAL_ERROR
- nine codes
- stable across versions
- MUST NOT invent ad-hoc code strings
negative_constraints:
- Implementations MUST NOT invent ad-hoc error code strings.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, PolicyRule:Decision_Policy.md§2, ContractName:Plans/Contracts_V0.md'
- 'ContractRef: ToolID:media.generate, PolicyRule:Decision_Policy.md§2'
```

### MGAC-032 - Slot Extraction Grammar Boundary

```yaml
plan_unit_id: MGAC-032
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: The natural-language slot extraction grammar is a deterministic regex-based mini grammar that extracts structured parameters from user prompts before media.generate is called and produces the request envelope fields.
gui_related: false
gui_classification_reason: The unit defines media/capability runtime, tool, routing, storage, parsing, or contract behavior rather than direct GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-032 instead of broad MGAC-001 source-preserving coverage.
- ContractRefs, aliases, exact tokens, examples, negative constraints, compatibility notes, stale/retired dispositions, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_generation_contract_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: slot_extraction_grammar_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0020
preserved_exact_tokens:
- Natural-language slot extraction grammar
- deterministic, regex-based mini grammar
- structured parameters
- user natural-language prompts
- extraction pipeline runs before `media.generate`
- request envelope fields
- §2.2
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, slot extraction, and media UI behavior while referenced owner docs retain their SSOT boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, PolicyRule:Decision_Policy.md§2'
```

### MGAC-033 - Raw And Normalized Prompt Inputs

```yaml
plan_unit_id: MGAC-033
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Slot pre-processing keeps both raw original user text and s_lower normalized lowercased copy before extraction.
gui_related: false
gui_classification_reason: The unit defines deterministic slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-033 instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: raw_and_normalized_prompt_inputs
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0021
preserved_exact_tokens:
- raw
- original user text
- s_lower
- normalized lowercased copy
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns deterministic media slot extraction grammar.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: The source span contains multiple separable slot-extraction parsing concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-034 - Trailing Controls Block Split Order

```yaml
plan_unit_id: MGAC-034
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: When a trailing controls block ends the prompt with parentheses or brackets and contains at least one control token, extraction splits body and controls, parses controls first, and removes the block before creative-prompt cleaning.
gui_related: false
gui_classification_reason: The unit defines deterministic slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-034 instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: trailing_controls_block_split_order
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0021
preserved_exact_tokens:
- trailing controls block
- prompt ends with `(...)` or `[...]`
- at least one control token
- split `body` + `controls`
- parse controls first
- remove the block from the prompt
- creative-prompt cleaning
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns deterministic media slot extraction grammar.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: The source span contains multiple separable slot-extraction parsing concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-035 - Malformed Controls Tolerance

```yaml
plan_unit_id: MGAC-035
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Malformed trailing controls with unmatched delimiters, empty control values, or unsupported control names are ignored as malformed tokens rather than failing the full request, and the cleaned creative prompt still proceeds through deterministic extraction.
gui_related: false
gui_classification_reason: The unit defines deterministic slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-035 instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: malformed_controls_tolerance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0021
preserved_exact_tokens:
- unmatched delimiters
- control keys with empty values
- unsupported control names
- ignore the malformed control token
- rather than failing the full request
- cleaned creative prompt
- deterministic extraction
negative_constraints:
- Malformed controls must not fail the full request.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns deterministic media slot extraction grammar.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: The source span contains multiple separable slot-extraction parsing concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-036 - Controls Block Regex

```yaml
plan_unit_id: MGAC-036
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: The controls-block regex is preserved exactly with named captures body, bracket, and controls and a 1-to-400 character controls capture limit.
gui_related: false
gui_classification_reason: The unit defines deterministic slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-036 instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: controls_block_regex
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0021
preserved_exact_tokens:
- Controls-block regex
- (?is)^(?P<body>.*?)(?:\s*(?P<bracket>\(|\[)\s*(?P<controls>[^)\]]{1,400})\s*(?:\)|\])\s*)$
- body
- bracket
- controls
- '{1,400}'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns deterministic media slot extraction grammar.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: The source span contains multiple separable slot-extraction parsing concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-037 - Control Token Gate Regex

```yaml
plan_unit_id: MGAC-037
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: The control token gate requires at least one recognized control token inside captured controls, using the preserved token vocabulary model, aspect, ratio, size, resolution, duration, voice, format, bpm, seed, negative, and quality.
gui_related: false
gui_classification_reason: The unit defines deterministic slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-037 instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: control_token_gate_regex
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0021
preserved_exact_tokens:
- Control token gate
- at least one must match
- \b(model|aspect|ratio|size|resolution|duration|voice|format|bpm|seed|negative|quality)\b
- model
- aspect
- ratio
- size
- resolution
- duration
- voice
- format
- bpm
- seed
- negative
- quality
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns deterministic media slot extraction grammar.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: The source span contains multiple separable slot-extraction parsing concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-038 - Prefix Kind Detection Priority

```yaml
plan_unit_id: MGAC-038
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Kind detection first uses prefix form at highest priority, preserving the image, video, tts, and music prefix regex.
gui_related: true
gui_classification_reason: The unit defines user-visible media-kind detection from natural language prompts.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-038 instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: prefix_kind_detection_priority
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0022
preserved_exact_tokens:
- Kind detection
- Prefix form
- highest priority
- (?is)^\s*(?P<prefix>image|video|tts|music)\s*:\s*
- image
- video
- tts
- music
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns deterministic media slot extraction grammar.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: The source span contains multiple separable slot-extraction parsing concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-039 - Keyword Kind Detection

```yaml
plan_unit_id: MGAC-039
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: If no prefix match exists, keyword-based kind detection uses the canonical image, video, tts, and music regex families.
gui_related: true
gui_classification_reason: The unit defines user-visible media-kind detection from natural language prompts.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-039 instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: keyword_kind_detection
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0022
preserved_exact_tokens:
- Keyword-based
- if no prefix match
- 'image: \b(image|picture|photo|logo|poster|thumbnail|cover)\b'
- 'video: \b(video|clip|animation|broll|b-roll)\b'
- 'tts: \b(tts|text to speech|read aloud|say this|voiceover|voice-over)\b'
- 'music: \b(music|song|beat|instrumental|soundtrack)\b'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns deterministic media slot extraction grammar.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: The source span contains multiple separable slot-extraction parsing concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-040 - Verb Fallback Ambiguity Gate

```yaml
plan_unit_id: MGAC-040
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Verb fallback is allowed only when prefix and keyword detection are unambiguous with a single kind match.
gui_related: true
gui_classification_reason: The unit defines user-visible media-kind detection from natural language prompts.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-040 instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: verb_fallback_ambiguity_gate
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0022
preserved_exact_tokens:
- Verb fallback
- only if the above are unambiguous
- single kind match
negative_constraints:
- Verb fallback must not run when kind detection is ambiguous.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns deterministic media slot extraction grammar.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: The source span contains multiple separable slot-extraction parsing concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-041 - Controls Override Precedence

```yaml
plan_unit_id: MGAC-041
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Controls-block key/value pairs override every other extraction source before ordered slot extraction proceeds.
gui_related: false
gui_classification_reason: The unit defines deterministic slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-041 instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: controls_override_precedence
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0023
preserved_exact_tokens:
- Deterministic precedence
- Controls-block key/values override everything
negative_constraints:
- Controls-block key/values override everything.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns deterministic media slot extraction grammar.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: The source span contains multiple separable slot-extraction parsing concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-042 - Deterministic Slot Order

```yaml
plan_unit_id: MGAC-042
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Slot extraction proceeds in the exact deterministic order model_override, count, aspect_ratio, size/resolution, duration, format, voice/style, quality, seed, bpm, and negative_prompt.
gui_related: false
gui_classification_reason: The unit defines deterministic slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on: []
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through MGAC-042 instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: deterministic_slot_order
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0023
preserved_exact_tokens:
- model_override
- count
- aspect_ratio
- size / `resolution`
- duration
- format
- voice` / `style
- quality
- seed
- bpm
- negative_prompt
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns deterministic media slot extraction grammar.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: The source span contains multiple separable slot-extraction parsing concerns; repeated source lineage preserves exact provenance without inventing subspans.
```

### MGAC-043 - Model Override Candidate Extraction

```yaml
plan_unit_id: MGAC-043
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Model override candidate extraction preserves the keyword-form matcher and @ shorthand matcher for media.generate model tokens before normalization and resolution. The preserved lookaround patterns are source lineage and behaviour reference; implementations use the equivalent lookaround-free canonical matchers in §3.4, which Rust regex accepts.
gui_related: false
gui_classification_reason: The unit defines deterministic media slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-041
- MGAC-042
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: model_override_candidate_extraction
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- (?is)\b(?:using|with|via|use|model)\s*(?:[:=]\s*)?(?P<model>@?[a-z0-9][a-z0-9._/\-\s]{0,80}?)(?=(?:\s*(?:,|;|\)|\]|\.$|$))|\s+\b(?:for|aspect|ratio|size|resolution|format|voice|duration|negative|quality|seed|bpm|variations?|versions?|options?)\b)
- (?i)(?<!\w)@(?P<model2>[a-z0-9][a-z0-9._/\-]{1,64})(?!\w)
- model_override
- '@ shorthand'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-044 - Model Override Normalization And Resolution

```yaml
plan_unit_id: MGAC-044
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Model override resolution normalizes the model key by lowercasing and collapsing spaces, underscores, and hyphens, then resolves alias -> exact model id -> exact displayName -> else MODEL_UNAVAILABLE while leaving media model aliases owned by Models_System.
gui_related: false
gui_classification_reason: The unit defines deterministic media slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-043
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: model_override_normalization_resolution
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- Normalize model key
- lowercase
- collapse spaces, underscores, and hyphens
- alias -> exact model id -> exact displayName -> else `MODEL_UNAVAILABLE`
- Nano Banana
- Nano Banana Pro
- Veo fast
- TTS flash
- TTS pro
- Plans/Models_System.md#MEDIA-ALIASES
negative_constraints:
- Do not restate the canonical media model alias table in this document.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, ContractName:Plans/Models_System.md#MODEL-ID, ContractName:Plans/Models_System.md#MEDIA-ALIASES'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-045 - Count Extraction And Clamp

```yaml
plan_unit_id: MGAC-045
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Count extraction preserves the digits pattern, optional one-through-ten word forms, safe max clamp default 8, and last-match-wins behavior.
gui_related: false
gui_classification_reason: The unit defines deterministic media slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-041
- MGAC-042
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: count_extraction_and_clamp
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- (?i)\b(?:(?:make|generate|create|give me|output|render)\s+)?(?P<count>\d{1,2})\s*(?:x\s*)?(?:variations?|versions?|options?|images?|pics?|pictures?|clips?|frames?)\b
- one through ten
- Clamp to safe max (default 8)
- Last match wins
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-046 - Aspect Ratio Extraction And Mapping

```yaml
plan_unit_id: MGAC-046
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Aspect ratio extraction preserves numeric and named forms and maps square to 1:1, portrait/vertical to 9:16, and landscape/horizontal/widescreen to 16:9.
gui_related: false
gui_classification_reason: The unit defines deterministic media slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-041
- MGAC-042
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: aspect_ratio_extraction_mapping
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- (?i)\b(?P<ar_w>\d{1,2})\s*:\s*(?P<ar_h>\d{1,2})\b
- (?i)\b(?P<ar_named>square|portrait|landscape|vertical|horizontal|widescreen)\b
- square = `1:1`
- portrait / `vertical` = `9:16`
- landscape / `horizontal` / `widescreen` = `16:9`
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-047 - Size Resolution Candidate Extraction

```yaml
plan_unit_id: MGAC-047
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Size and resolution candidate extraction preserves image pixel sizes, image k-form sizes, and video resolution tokens before deterministic envelope assignment.
gui_related: false
gui_classification_reason: The unit defines deterministic media slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-041
- MGAC-042
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: size_resolution_candidate_extraction
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- (?i)\b(?:size|resolution|res)\s*[:=]?\s*(?P<size_px>512|768|1024|1152|1280|1536|2048|3072|4096)\s*(?:px|pixels)?\b
- (?i)\b(?:size|resolution|res)\s*[:=]?\s*(?P<size_k>2k|4k|8k)\b
- (?i)\b(?P<vres>720p|1080p|1440p|2160p|4k)\b
- size_px
- size_k
- vres
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-048 - Size Resolution Envelope Assignment Guards

```yaml
plan_unit_id: MGAC-048
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Size and resolution assignment does not treat bare numbers as size except in controls or trailing comma controls, maps size_px to size, maps size_k to numeric size plus symbolic resolution, maps vres to video resolution, and prevents image creative-prose vres or vres from overriding image size_k-derived resolution.
gui_related: false
gui_classification_reason: The unit defines deterministic media slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-047
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: size_resolution_envelope_assignment_guards
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- Bare numbers are **not** treated as size unless they appear in a controls block or trailing comma controls.
- '`size_px` populates `size`.'
- '`size_k` populates `size` using `2k -> 2048`, `4k -> 4096`, `8k -> 8192`, and also populates `resolution` with the symbolic token.'
- '`vres` populates `resolution` for `kind=video`'
- for `kind=image`, bare `vres` matches in creative prose are ignored unless provided in a keyed controls context
- '`size_k` is authoritative'
negative_constraints:
- Bare numbers must not be treated as size unless they appear in a controls block or trailing comma controls.
- For image requests, vres must not override size_k-derived resolution.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, PolicyRule:Decision_Policy.md§2'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-049 - Duration Extraction For Video Music

```yaml
plan_unit_id: MGAC-049
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Duration extraction applies only to video and music, preserving keyworded seconds matching and bare seconds matching only inside controls blocks or trailing controls.
gui_related: false
gui_classification_reason: The unit defines deterministic media slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-041
- MGAC-042
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: duration_extraction_video_music
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- (?i)\b(?:for|duration|length)\s*(?P<secs>\d{1,3}(?:\.\d+)?)\s*(?:s|sec|secs|second|seconds)\b
- (?i)\b(?P<secs2>\d{1,3}(?:\.\d+)?)\s*(?:s|sec|secs)\b
- video/music only
- Bare (only in controls block or trailing controls)
negative_constraints:
- Bare duration values are valid only in controls block or trailing controls.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-050 - Format Extraction

```yaml
plan_unit_id: MGAC-050
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Format extraction preserves the exact keyworded matcher and canonical output token set for image, video, and audio media outputs.
gui_related: false
gui_classification_reason: The unit defines deterministic media slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-041
- MGAC-042
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: format_extraction
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- (?i)\b(?:format|output|export|as)\s*[:=]?\s*(?P<fmt>png|jpg|jpeg|webp|gif|mp4|mov|wav|mp3|flac|pcm16)\b
- png
- jpg
- jpeg
- webp
- gif
- mp4
- mov
- wav
- mp3
- flac
- pcm16
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-051 - TTS Voice Extraction

```yaml
plan_unit_id: MGAC-051
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: TTS voice extraction preserves the voice ID matcher and voice-style phrase matcher.
gui_related: false
gui_classification_reason: The unit defines deterministic media slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-041
- MGAC-042
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: tts_voice_extraction
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- (?i)\bvoice\s*[:=]\s*(?P<voice>[a-z0-9][a-z0-9 _\-]{0,32})\b
- (?i)\bin\s+a[n]?\s+(?P<voice_style>[^,.;]{1,40})\s+voice\b
- Voice ID
- Voice style
- TTS
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-052 - Quality Candidate And Keyword Guard

```yaml
plan_unit_id: MGAC-052
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Quality extraction preserves draft/standard/high candidate matching and phrase mapping, but quality is set only from controls-block or quality-keyword phrases and never from plain descriptive adjectives in the creative prompt.
gui_related: false
gui_classification_reason: The unit defines deterministic media slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-041
- MGAC-042
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: quality_candidate_keyword_guard
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- (?i)\b(?P<qual>draft|standard|high)\b
- quick draft -> `draft`
- high quality -> `high`
- 'quality: high'
- quality=standard
- draft quality
negative_constraints:
- Plain descriptive adjectives in the creative prompt MUST NOT set `quality`.
- Bare lexical matches are candidate tokens only.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, PolicyRule:Decision_Policy.md§2'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-053 - Seed Extraction

```yaml
plan_unit_id: MGAC-053
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Seed extraction preserves the keyworded integer matcher for one-to-ten digit seed values.
gui_related: false
gui_classification_reason: The unit defines deterministic media slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-041
- MGAC-042
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: seed_extraction
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- (?i)\bseed\s*[:=]?\s*(?P<seed>\d{1,10})\b
- seed
- 1,10
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-054 - BPM Extraction

```yaml
plan_unit_id: MGAC-054
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: BPM extraction preserves both number-before-bpm and bpm-keyed forms with bpm and bpm2 capture groups.
gui_related: false
gui_classification_reason: The unit defines deterministic media slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-041
- MGAC-042
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: bpm_extraction
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- (?i)\b(?P<bpm>\d{2,3})\s*bpm\b|\bbpm\s*[:=]\s*(?P<bpm2>\d{2,3})\b
- bpm
- bpm2
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-055 - Negative Prompt Extraction And Dedupe

```yaml
plan_unit_id: MGAC-055
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Negative prompt extraction preserves explicit negative prompt parsing, avoid-clause collection, and combined explicit-plus-avoid dedupe while preserving order.
gui_related: false
gui_classification_reason: The unit defines deterministic media slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-041
- MGAC-042
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: negative_prompt_extraction_dedupe
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- (?is)\bnegative\s+prompt\s*[:=]\s*(?P<neg>"[^"]{1,200}"|\'[^\']{1,200}\'|[^,;\n]{1,200})
- (?is)\b(?:without|no|avoid)\s+(?P<avoid>[^,.;\n]{1,80})
- Combine explicit + avoid list
- dedupe
- preserve order
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-056 - Prompt Cleaning After Slot Extraction

```yaml
plan_unit_id: MGAC-056
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Prompt cleaning removes a detected controls block and only matched spans introduced by control keywords while preserving all remaining creative prompt text.
gui_related: false
gui_classification_reason: The unit defines deterministic media slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-034
- MGAC-041
- MGAC-042
- MGAC-043
- MGAC-044
- MGAC-045
- MGAC-046
- MGAC-047
- MGAC-048
- MGAC-049
- MGAC-050
- MGAC-051
- MGAC-052
- MGAC-053
- MGAC-054
- MGAC-055
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: prompt_cleaning_after_slot_extraction
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- 'If a controls block is present: remove it from the creative prompt.'
- Remove only matched spans introduced by control keywords
- using
- model
- size
- aspect
- ratio
- resolution
- format
- voice
- duration
- negative
- quality
- seed
- bpm
- Preserve remaining text as the creative prompt.
negative_constraints:
- Prompt cleaning must not remove unmatched creative prompt text.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-057 - Capability Picker Dropdown Items

```yaml
plan_unit_id: MGAC-057
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: The composer capability picker dropdown exposes Image, Video, TTS, and Music rows mapped respectively to media.image, media.video, media.tts, and media.music.
gui_related: true
gui_classification_reason: The unit defines user-visible capability picker, disabled-state presentation, UI copy, or interactive media behavior.
split_recommended: true
depends_on:
- MGAC-004
- MGAC-005
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_capability_picker_gui_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: capability_picker_dropdown_items
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- '4'
- CAPABILITY-PICKER
- Composer dropdown
- Image
- '`media.image`'
- Video
- '`media.video`'
- TTS
- '`media.tts`'
- Music
- '`media.music`'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-058 - Disabled Capability Presentation Accessibility

```yaml
plan_unit_id: MGAC-058
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Disabled capabilities remain visible, greyed out, keyboard-focusable, and expose the same disabled reason through hover, focus, and assistive-technology description channels using listbox/option semantics rather than color alone.
gui_related: true
gui_classification_reason: The unit defines user-visible capability picker, disabled-state presentation, UI copy, or interactive media behavior.
split_recommended: true
depends_on:
- MGAC-057
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_capability_picker_gui_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: disabled_capability_presentation_accessibility
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- Disabled capabilities
- visible
- greyed out
- tooltip
- hover
- focus
- role=listbox
- role=option
- assistive technologies
- rather than color alone
negative_constraints:
- Disabled reason must be exposed through tooltip/description rather than color alone.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, Invariant:INV-003'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-059 - Missing Media Provider Footer Copy

```yaml
plan_unit_id: MGAC-059
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: When visible media capabilities are disabled because no eligible media generation provider route is configured, the dropdown footer shows route-specific setup copy and helper links without implying Gemini or AI Studio is the default media source. The old Gemini-access copy remains preserved only as source-lineage.
gui_related: true
gui_classification_reason: The unit defines user-visible capability picker, disabled-state presentation, UI copy, or interactive media behavior.
split_recommended: true
depends_on:
- MGAC-057
- MGAC-058
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_capability_picker_gui_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: missing_media_provider_footer_copy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- Configure Gemini access in Settings → Authentication.
- Sign in with Gemini OAuth or add a Google/Gemini API key.
- '[Get API key]'
- Google AI Studio API-key page
- MUST NOT imply AI Studio is the only valid source of Gemini API keys
negative_constraints:
- The surrounding copy MUST NOT imply AI Studio is the only valid source of Gemini API keys.
- The active footer MUST NOT use Gemini as the generic missing-media setup path.
compatibility_only_notes:
- Old Gemini access copy and Get API key link are retained only as source-lineage examples.
stale_retired_dispositions:
- Gemini-default media setup footer is retired by MGAC-094 through MGAC-097.
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, Invariant:INV-003, ContractName:Plans/rewrite-tie-in-memo.md'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-060 - Shared Missing Configuration Footer Pinning

```yaml
plan_unit_id: MGAC-060
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: When multiple visible capabilities share the missing-configuration disabled reason, the dropdown shows the footer banner once, keeps it pinned at the bottom while the list scrolls, and still preserves per-item disabled reasons on hover/focus.
gui_related: true
gui_classification_reason: The unit defines user-visible capability picker, disabled-state presentation, UI copy, or interactive media behavior.
split_recommended: true
depends_on:
- MGAC-057
- MGAC-058
- MGAC-059
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_capability_picker_gui_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: shared_missing_configuration_footer_pinning
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- show the footer banner once
- pinned at the bottom of the dropdown
- while the list scrolls
- supplemental guidance
- per-item disabled reasons remain visible on hover/focus
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Multi-Account.md'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-061 - Cursor Backend Media Capability Behavior

```yaml
plan_unit_id: MGAC-061
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: For the Cursor backend, generated media is enabled only when Cursor declares a verified generated-media route; image-input proof alone is not generated-image support. Unsupported Cursor media kinds remain disabled with BACKEND_UNSUPPORTED, Cursor does not create a separate Gemini account model, and non-Cursor media follows provider/model generated_media_routes[] routing.
gui_related: false
gui_classification_reason: The unit defines backend capability routing behavior rather than direct GUI presentation.
split_recommended: true
depends_on:
- MGAC-019
- MGAC-020
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "For the Cursor backend, generated media is enabled only when Cursor declares a verified generated-media route, and image-input proof alone does not enable generated-image output."
- "Unsupported Cursor media kinds remain disabled with BACKEND_UNSUPPORTED, and Cursor gains no separate Gemini account model."
- "Non-Cursor media follows provider and model generated_media_routes[] routing rather than the Cursor route rules."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_backend_routing_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: cursor_backend_media_capability_behavior
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- Cursor
- image remains enabled through Cursor-native image generation
- video, TTS, and music
- 'disabled_reason: BACKEND_UNSUPPORTED'
- does not create a separate Gemini account model
- '### 2.4 Backend routing'
negative_constraints:
- Cursor image special casing must not create a separate Gemini account model.
- Cursor image-input/API-key proof must not enable generated-image output without a generated-media route.
compatibility_only_notes:
- The exact phrases "image remains enabled through Cursor-native image generation" and "canonical requested/effective Gemini routing" are retired source-lineage phrases.
stale_retired_dispositions:
- Cursor-native image generation as an always-on route is retired pending future proof.
- Gemini-default non-Cursor routing is retired.
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ToolID:media.generate, ContractName:Plans/CLI_Bridged_Providers.md'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-062 - Enabled Capability Click Prompt Insertion

```yaml
plan_unit_id: MGAC-062
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Clicking an enabled capability item inserts the corresponding pre-authored assistant prompt into the chat composer and points users to the exact prompt strings per capability.
gui_related: true
gui_classification_reason: The unit defines user-visible capability picker, disabled-state presentation, UI copy, or interactive media behavior.
split_recommended: true
depends_on:
- MGAC-057
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_capability_picker_gui_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: enabled_capability_click_prompt_insertion
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- Clicking an **enabled** capability item
- pre-authored assistant prompt
- chat composer
- §5
- exact prompt strings per capability
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-063 - Inline Model Override Example

```yaml
plan_unit_id: MGAC-063
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: A per-message model override may appear inline in the prompt, including the exact Nano Banana Pro image example, and applies only to one generation request without changing the model configured in Settings.
gui_related: false
gui_classification_reason: The unit defines deterministic media slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-043
- MGAC-044
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_slot_extraction_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: inline_model_override_example
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- Generate an image of a sunset over mountains using Nano Banana Pro
- model_override
- Nano Banana Pro
- alias → exact model id → exact displayName → else `MODEL_UNAVAILABLE`
- single generation request
- does not change the model configured in Settings
negative_constraints:
- Per-message model overrides must not change the model configured in Settings.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, ContractName:Plans/Models_System.md#MODEL-ID'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-064 - Capability Picker Runtime Refresh

```yaml
plan_unit_id: MGAC-064
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: The capability picker refreshes after Settings or provider-state changes that affect capability evaluation and preserves already typed composer text while recalculating only picker contents and footer/banner state.
gui_related: true
gui_classification_reason: The unit defines user-visible capability picker, disabled-state presentation, UI copy, or interactive media behavior.
split_recommended: true
depends_on:
- MGAC-014
- MGAC-057
- MGAC-058
- MGAC-060
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "The capability picker refreshes after a Settings or provider-state change that affects capability evaluation."
- "The refresh keeps the composer text the user has already typed."
- "The refresh recalculates only the picker contents and the footer/banner state."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_capability_picker_gui_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: capability_picker_runtime_refresh
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- Settings or provider-state changes
- signing in with Gemini OAuth
- saving a Gemini API key
- toggling a media capability off
- switching providers
- recovering an MCP/provider bridge
- MUST preserve composer text
- picker contents and footer/banner state are recalculated
negative_constraints:
- Capability picker refresh must not clear composer text already typed by the user.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, Invariant:INV-003, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-065 - Capability Click Prompt Copy

```yaml
plan_unit_id: MGAC-065
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: The four media capability click prompts are canonical verbatim UI copy for Image, Video, TTS, and Music surfaces.
gui_related: true
gui_classification_reason: The unit defines user-visible capability picker, disabled-state presentation, UI copy, or interactive media behavior.
split_recommended: true
depends_on:
- MGAC-062
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_ui_copy_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: capability_click_prompt_copy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- UI-COPY
- What image are we generating? Describe the subject, style, and optionally aspect ratio (1:1, 16:9), size (1024, 2048), and how many variations you want.
- What video are we generating? Describe the scene, camera/style, duration, and aspect ratio/resolution if you have a preference.
- What text should I speak, and what voice/style should it use? You can also choose output format (WAV/MP3) if available.
- What music are we generating? Share genre, mood, tempo (BPM), and duration. If you want, mention instruments or references.
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, Invariant:INV-003'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-066 - Disabled Reason Message Copy

```yaml
plan_unit_id: MGAC-066
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: The six disabled-reason messages are canonical verbatim UI copy for NOT_CONFIGURED, MODEL_UNAVAILABLE, ADMIN_DISABLED, BACKEND_UNSUPPORTED, RATE_LIMITED, and QUOTA_EXCEEDED. BACKEND_UNSUPPORTED has three verbatim variants; the Image-Generation-only message appears only when the active backend has a verified image generated_media_route (its own unexpired image probe), no verified video or audio route, and the disabled capability is video, TTS or music. In every other BACKEND_UNSUPPORTED case a no-verified-route message appears, namely the variant that offers to verify this backend's route in Settings -> Providers only when the active backend has a route row for that output mode in support_state unverified (the probe admits it), and the variant without the verify action when it has no such row or its row is disabled, unsupported or capability_gated.
gui_related: true
gui_classification_reason: The unit defines user-visible capability picker, disabled-state presentation, UI copy, or interactive media behavior.
split_recommended: true
depends_on:
- MGAC-006
- MGAC-058
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_ui_copy_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: disabled_reason_message_copy
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- This feature requires an eligible media generation provider route. Configure a supported provider account, profile, credential, or API key in Settings -> Providers, then try again.
- That model isn't available with the current provider account, profile, auth mode, API key, or media route (or it isn't enabled). Pick a different model in Settings, or ask 'What models are available?'
- This feature is disabled in Settings. Enable it under Media settings, then try again.
- The current backend supports Image Generation only. To use Video/TTS/Music, use a provider route with verified generated-media support for that kind.
- The current backend has no verified generated-media route for this kind. Use a provider route with verified generated-media support, or verify this backend's route in Settings -> Providers.
- The current backend has no verified generated-media route for this kind. Use a provider route with verified generated-media support.
- This feature is temporarily rate-limited. Wait a moment and try again.
- API quota for this feature has been exhausted. Check your provider usage dashboard or wait for quota to reset.
- NOT_CONFIGURED
- MODEL_UNAVAILABLE
- ADMIN_DISABLED
- BACKEND_UNSUPPORTED
- RATE_LIMITED
- QUOTA_EXCEEDED
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ContractName:Plans/rewrite-tie-in-memo.md'
- 'ContractRef: ToolID:capabilities.get, ContractName:Plans/Models_System.md#MODEL-ID'
- 'ContractRef: ToolID:capabilities.get, Invariant:INV-003'
- 'ContractRef: ToolID:capabilities.get, ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Multi-Account.md'
- 'ContractRef: ToolID:capabilities.get, Invariant:INV-003'
- 'ContractRef: ToolID:capabilities.get, Invariant:INV-003'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-067 - AC-MED01 Capability Return Shape

```yaml
plan_unit_id: MGAC-067
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED01 requires capabilities.get to return all media capabilities and registered provider-tool capabilities with enabled_on_instance, usable_now, blocked_reason, disabled_reason, and setup_hint fields.
gui_related: false
gui_classification_reason: The unit defines a testable acceptance criterion or contract assertion rather than direct GUI presentation.
split_recommended: true
depends_on:
- MGAC-004
- MGAC-005
- MGAC-008
- MGAC-009
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med01_capability_return_shape
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED01
- capabilities.get
- media.image
- media.video
- media.tts
- media.music
- enabled
- disabled_reason
- setup_hint
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Media_Generation_and_Capabilities.md, ContractName:Plans/Progression_Gates.md'
- 'ContractRef: ToolID:capabilities.get'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-068 - AC-MED02 Disabled Reason Enum Integrity

```yaml
plan_unit_id: MGAC-068
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED02 requires disabled_reason values to be exactly the six canonical values from section 1.3 with no ad-hoc reason strings.
gui_related: false
gui_classification_reason: The unit defines a testable acceptance criterion or contract assertion rather than direct GUI presentation.
split_recommended: true
depends_on:
- MGAC-006
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med02_disabled_reason_enum_integrity
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED02
- disabled_reason
- six canonical values
- §1.3
- No ad-hoc reason strings
negative_constraints:
- No ad-hoc reason strings are permitted.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, PolicyRule:Decision_Policy.md§2'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-069 - AC-MED03 Cursor Without Gemini

```yaml
plan_unit_id: MGAC-069
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED03 requires Cursor without a verified Cursor generated-media route to keep generated-media output disabled or capability-gated; image-input proof alone must not enable media.image, and unsupported Cursor media kinds use BACKEND_UNSUPPORTED or a route-specific unavailable state.
gui_related: false
gui_classification_reason: The unit defines a testable acceptance criterion or contract assertion rather than direct GUI presentation.
split_recommended: true
depends_on:
- MGAC-019
- MGAC-061
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "With Cursor active and no verified Cursor generated-media route, media.image stays disabled or capability-gated, and image-input proof alone does not enable it."
- "Unsupported Cursor media kinds for video, tts and music report BACKEND_UNSUPPORTED or a route-specific unavailable state."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med03_cursor_without_generated_media_route
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED03
- Cursor
- media.image
- Cursor-native generation
- media.video
- media.tts
- media.music
- BACKEND_UNSUPPORTED
negative_constraints: []
compatibility_only_notes:
- The old "Cursor without eligible Gemini configuration" criterion is retired source-lineage.
stale_retired_dispositions:
- Gemini configuration no longer governs Cursor generated-media availability.
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ToolID:media.generate, ContractName:Plans/CLI_Bridged_Providers.md'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-070 - AC-MED03A Cursor With Gemini Configured

```yaml
plan_unit_id: MGAC-070
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED03A requires Cursor generated-media availability to depend on Cursor's own verified generated-media route. Valid Gemini Direct or other provider credentials do not make Cursor a generated-media backend; requested/effective routing must disclose any switch to the actual media provider.
gui_related: false
gui_classification_reason: The unit defines a testable acceptance criterion or contract assertion rather than direct GUI presentation.
split_recommended: true
depends_on:
- MGAC-019
- MGAC-061
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "With a valid Gemini API key or a Gemini OAuth account configured, Cursor media availability still depends on Cursor's own verified generated-media route, so those credentials enable no Cursor image, video, tts or music output."
- "Requested and effective routing discloses a switch to the provider that actually generated, so a request made on Cursor that generated through Gemini names the Gemini route in the effective disclosure."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med03a_cursor_with_other_provider_configured
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED03A
- valid Gemini API key
- Gemini OAuth account
- image MUST remain enabled via Cursor-native generation
- video
- tts
- music
- BACKEND_UNSUPPORTED
negative_constraints: []
compatibility_only_notes:
- The old "Cursor with valid Gemini API key and/or OAuth account" criterion is retired source-lineage.
stale_retired_dispositions:
- Gemini credentials no longer enable Cursor-native image generation.
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ToolID:media.generate, ContractName:Plans/Multi-Account.md'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-071 - AC-MED04 Non Cursor Eligible Gemini

```yaml
plan_unit_id: MGAC-071
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED04 requires non-Cursor media capabilities to be eligible only for media kinds declared by the resolved provider/model generated_media_routes[] entry, subject to Settings > Media toggles, route/model availability, and provider-specific support states. An eligible account alone does not guarantee all media kinds are enabled.
gui_related: false
gui_classification_reason: The unit defines a testable acceptance criterion or contract assertion rather than direct GUI presentation.
split_recommended: true
depends_on:
- MGAC-020
- MGAC-021
- MGAC-022
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A non-Cursor media capability is eligible only for a media kind declared by the resolved provider/model generated_media_routes[] entry."
- "An eligible account on its own does not make every media kind enabled."
- "Eligibility is also subject to the Settings > Media toggles, route and model availability, and provider-specific support states."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med04_non_cursor_eligible_generated_media_route
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED04
- non-Cursor
- eligible Gemini account
- per-capability Settings > Media toggle
- ADMIN_DISABLED
- MODEL_UNAVAILABLE
- An eligible account alone does NOT guarantee all four are enabled.
negative_constraints:
- An eligible account alone does NOT guarantee all four are enabled.
compatibility_only_notes:
- The old "eligible Gemini account" criterion is retained only as source-lineage.
stale_retired_dispositions:
- Gemini-default non-Cursor media routing is retired.
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ToolID:media.generate, ContractName:Plans/Multi-Account.md'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-072 - AC-MED05 Non Cursor Missing Generated Media Route

```yaml
plan_unit_id: MGAC-072
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED05 requires generated-media capabilities to be disabled with NOT_CONFIGURED, UNSUPPORTED, CAPABILITY_GATED, or the more specific provider/account state when the active backend is non-Cursor and no eligible provider/model generated-media route exists for the resolved request/policy.
gui_related: false
gui_classification_reason: The unit defines a testable acceptance criterion or contract assertion rather than direct GUI presentation.
split_recommended: true
depends_on:
- MGAC-020
- MGAC-022
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "When the active backend is non-Cursor and no eligible provider or model generated-media route exists for the resolved request/policy, the generated-media capability is disabled with NOT_CONFIGURED, UNSUPPORTED, CAPABILITY_GATED or the more specific provider or account state."
- "A missing eligible route is not reported as zero-cost success or as generic Gemini setup."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med05_non_cursor_missing_generated_media_route
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED05
- non-Cursor
- no eligible Gemini account
- resolved request/policy
- NOT_CONFIGURED
negative_constraints:
- No eligible provider/model generated-media route must not be reported as zero-cost success or generic Gemini setup.
compatibility_only_notes:
- The old "no eligible Gemini account" criterion is retained only as source-lineage.
stale_retired_dispositions:
- Gemini-default non-Cursor NOT_CONFIGURED behavior is retired.
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ToolID:media.generate, ContractName:Plans/Prompt_Pipeline.md#EFFECTIVE-RESOLUTION-RECORD'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-073 - AC-MED06 Model Override Acceptance

```yaml
plan_unit_id: MGAC-073
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED06 requires model_override to resolve by alias -> exact model id -> exact displayName -> else MODEL_UNAVAILABLE and not change persistent Settings.
gui_related: false
gui_classification_reason: The unit defines a testable acceptance criterion or contract assertion rather than direct GUI presentation.
split_recommended: true
depends_on:
- MGAC-043
- MGAC-044
- MGAC-063
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med06_model_override_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED06
- model_override
- alias -> exact model id -> exact displayName -> else MODEL_UNAVAILABLE
- MUST NOT change the persistent model in Settings
negative_constraints:
- The override MUST NOT change the persistent model in Settings.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, ContractName:Plans/Models_System.md#MODEL-ID'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-074 - AC-MED07 Disabled Picker Display Acceptance

```yaml
plan_unit_id: MGAC-074
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED07 requires the capability picker to display disabled capabilities as greyed-out items with the appropriate section 5.2 disabled-reason tooltip.
gui_related: true
gui_classification_reason: The unit defines a testable GUI-facing capability picker, UI copy, accessibility, or account-plan presentation criterion.
split_recommended: true
depends_on:
- MGAC-058
- MGAC-066
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med07_disabled_picker_display_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED07
- capability picker dropdown
- disabled capabilities
- greyed-out items
- tooltip
- §5.2
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, Invariant:INV-003'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-075 - AC-MED08 Capability Click Prompt Acceptance

```yaml
plan_unit_id: MGAC-075
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED08 requires clicking an enabled capability in the picker to insert the corresponding verbatim prompt from section 5.1 into the chat composer.
gui_related: true
gui_classification_reason: The unit defines a testable GUI-facing capability picker, UI copy, accessibility, or account-plan presentation criterion.
split_recommended: true
depends_on:
- MGAC-062
- MGAC-065
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med08_capability_click_prompt_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED08
- enabled capability
- picker
- verbatim prompt
- §5.1
- chat composer
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, Invariant:INV-003'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-076 - AC-MED09 Persona Capability Lookup Acceptance

```yaml
plan_unit_id: MGAC-076
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED09 requires the Assistant and Interviewer to call capabilities.get when users ask about capabilities or features, including the PRD Builder workflow.
gui_related: false
gui_classification_reason: The unit defines a testable acceptance criterion or contract assertion rather than direct GUI presentation.
split_recommended: true
depends_on:
- MGAC-010
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med09_persona_capability_lookup_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED09
- Assistant
- Interviewer
- capabilities.get
- PRD Builder workflow
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ContractName:Plans/Personas.md, ContractName:Plans/chain-wizard-flexibility.md'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-077 - AC-MED10 DRY Anchor Reference Acceptance

```yaml
plan_unit_id: MGAC-077
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED10 requires media-generation and capability references across plan documents to reference this document anchors rather than restating rules.
gui_related: false
gui_classification_reason: The unit defines a testable acceptance criterion or contract assertion rather than direct GUI presentation.
split_recommended: true
depends_on:
- MGAC-003
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med10_dry_anchor_reference_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED10
- Plans/Media_Generation_and_Capabilities.md
- anchors
- DRY
- rather than restating rules
negative_constraints:
- Other docs must reference anchors rather than restating media-generation or capability rules.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-078 - AC-MED11 Admin Toggle Disablement Acceptance

```yaml
plan_unit_id: MGAC-078
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED11 requires an otherwise available capability with Settings > Media toggle OFF to return disabled with ADMIN_DISABLED.
gui_related: false
gui_classification_reason: The unit defines a testable acceptance criterion or contract assertion rather than direct GUI presentation.
split_recommended: true
depends_on:
- MGAC-007
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "An otherwise available capability whose Settings > Media toggle is OFF returns disabled with ADMIN_DISABLED."
- "When the Settings > Media toggle is OFF and a disabled cause that outranks ADMIN_DISABLED also applies, that higher-precedence cause is the single disabled_reason returned rather than ADMIN_DISABLED (MGAC-007)."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med11_admin_toggle_disablement_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED11
- Settings > Media toggle
- 'OFF'
- ADMIN_DISABLED
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, Invariant:INV-003'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-079 - AC-MED12 Disable Reason Precedence Acceptance

```yaml
plan_unit_id: MGAC-079
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED12 requires infrastructure-disabled conditions to take precedence over admin-toggle disablement and not return ADMIN_DISABLED in those cases.
gui_related: false
gui_classification_reason: The unit defines a testable acceptance criterion or contract assertion rather than direct GUI presentation.
split_recommended: true
depends_on:
- MGAC-007
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "When a capability is both infrastructure-disabled and admin-toggle disabled, the reported reason is the infrastructure one and not ADMIN_DISABLED."
- "An infrastructure-disabled condition does not return ADMIN_DISABLED."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med12_disable_reason_precedence_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED12
- BACKEND_UNSUPPORTED
- NOT_CONFIGURED
- RATE_LIMITED
- QUOTA_EXCEEDED
- ADMIN_DISABLED
- precedence in §1.4
negative_constraints:
- Infrastructure-disabled reasons must take precedence over ADMIN_DISABLED.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, PolicyRule:Decision_Policy.md§2'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-080 - AC-MED13 Non Cursor Route Auth Resolution

```yaml
plan_unit_id: MGAC-080
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED13 requires non-Cursor media.generate to use standard requested/effective provider/account/route auth resolution and forbids silent oauth/api_key or provider-route cross-fallback.
gui_related: false
gui_classification_reason: The unit defines a testable acceptance criterion or contract assertion rather than direct GUI presentation.
split_recommended: true
depends_on:
- MGAC-020
- MGAC-022
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A non-Cursor media.generate call resolves its provider, account and route through the standard requested/effective auth resolution."
- "An explicit oauth request does not silently cross-fallback to api_key, and an explicit api_key request does not silently cross-fallback to oauth."
- "An explicit provider or media-route request does not silently cross-fallback to another provider."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med13_non_cursor_route_auth_resolution
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED13
- non-Cursor
- media.generate
- requested/effective Gemini auth/account resolution
- oauth
- api_key
- MUST NOT silently cross-fallback
negative_constraints:
- Explicit oauth and explicit api_key requests MUST NOT silently cross-fallback to the other auth surface.
- Explicit provider/media-route requests MUST NOT silently cross-fallback to another provider.
compatibility_only_notes:
- The exact phrase "requested/effective Gemini auth/account resolution" is retained only as source-lineage.
stale_retired_dispositions:
- Gemini-default auth resolution for non-Cursor media is retired.
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, ContractName:Plans/Multi-Account.md, ContractName:Plans/Prompt_Pipeline.md#EFFECTIVE-RESOLUTION-RECORD'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-081 - AC-MED13A Route Dependent Media Disclosure

```yaml
plan_unit_id: MGAC-081
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED13A requires media availability, usage/quota disclosure, and account/plan UI to stay route-dependent and not collapse provider/media routes into a stale mixed-account bucket. Gemini Direct remains a route-specific provider where verified; Gemini CLI, Gemini CLI OAuth, Google/Vertex Gemini CLI rows, and Nanobanana remain retired/source-lineage only.
gui_related: true
gui_classification_reason: The unit defines a testable GUI-facing capability picker, UI copy, accessibility, or account-plan presentation criterion.
split_recommended: true
depends_on:
- MGAC-020
- MGAC-021
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Media availability, usage and quota disclosure and the account/plan rows stay route-dependent, so two routes are not listed in one mixed-account bucket."
- "The account/plan rows import their labels from the Multi-Account and usage owners instead of a media-local bucket, and Gemini CLI, Gemini CLI OAuth, Google/Vertex Gemini CLI rows and Nanobanana are not surfaced as active media setup."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med13a_route_dependent_media_disclosure
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED13A
- Gemini Direct
- key-only/API-key-backed
- Gemini CLI OAuth
- API-key
- Google/Vertex rows
- UI MUST NOT collapse
- stale-canon mixed-account bucket
negative_constraints:
- UI MUST NOT collapse route-dependent media rows into one stale-canon mixed-account bucket.
- UI MUST NOT surface retired Gemini CLI rows as active media setup.
compatibility_only_notes:
- Gemini CLI OAuth, Google/Vertex rows, and stale-canon mixed-account wording are retained only as source-lineage.
stale_retired_dispositions:
- Legacy shorthand that treats Gemini as one mixed-account provider is stale canon.
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, ContractName:Plans/Multi-Account.md, ContractName:Plans/Prompt_Pipeline.md#EFFECTIVE-RESOLUTION-RECORD'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-082 - AC-MED14 Artifact Response Storage

```yaml
plan_unit_id: MGAC-082
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED14 requires media.generate artifacts to be stored as BLAKE3-addressed payloads in the payload store (SP-337), returned as artifact:// refs with artifact_id, kind, mime, sha256, bytes and meta, with no per-request directory or manifest.json required and no inline data_uri response field; generated media keeps its exact bytes.
gui_related: false
gui_classification_reason: The unit defines a testable acceptance criterion or contract assertion rather than direct GUI presentation.
split_recommended: true
depends_on:
- MGAC-025
- MGAC-026
- MGAC-027
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A media.generate artifact is stored as a BLAKE3-addressed payload in the payload store and returned as an artifact:// ref."
- "The returned artifact ref carries artifact_id, kind, mime, sha256, bytes and meta."
- "The response carries no inline data_uri field, and neither a per-request directory nor a manifest.json is required."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med14_artifact_response_storage
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED14
- .puppet-master/artifacts/media/<request_id>/output_000.<ext>
- manifest.json
- artifact_id
- kind
- mime
- artifact://
- sha256
- bytes
- meta
- data_uri
negative_constraints:
- No inline data_uri field is permitted in the response.
compatibility_only_notes: []
stale_retired_dispositions:
- 'Amended 2026-10-31 (DL-270, SP-337): the files under .puppet-master/artifacts/media/<request_id>/output_000.<ext> and the co-located manifest.json are retired as live files; artifact fields now sit in the seglog result record beside the payload ref.'
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, PolicyRule:Decision_Policy.md§2'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-083 - AC-MED15 Stable Error Code Acceptance

```yaml
plan_unit_id: MGAC-083
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED15 requires media.generate failure error.code values to be exactly the nine canonical stable error codes from section 2.6 with no ad-hoc strings.
gui_related: false
gui_classification_reason: The unit defines a testable acceptance criterion or contract assertion rather than direct GUI presentation.
split_recommended: true
depends_on:
- MGAC-031
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med15_stable_error_code_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED15
- error.code
- media.generate
- nine canonical stable error codes
- §2.6
- No ad-hoc error code strings
negative_constraints:
- No ad-hoc error code strings are permitted.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, PolicyRule:Decision_Policy.md§2'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-084 - AC-MED16 Runtime Registry Snapshot Acceptance

```yaml
plan_unit_id: MGAC-084
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED16 requires capabilities.get to evaluate provider-tool capabilities from the current runtime registry snapshot at call time, including built-ins, enabled MCP-discovered tools, and provider-exposed active-backend tools, without stale cached enablement.
gui_related: false
gui_classification_reason: The unit defines a testable acceptance criterion or contract assertion rather than direct GUI presentation.
split_recommended: true
depends_on:
- MGAC-011
- MGAC-012
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med16_runtime_registry_snapshot_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED16
- current runtime registry snapshot
- built-ins
- enabled MCP-discovered tools
- provider-exposed tools
- active backend
- MUST NOT be returned after Settings/provider changes
negative_constraints:
- Stale cached enablement MUST NOT be returned after Settings/provider changes.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, ContractName:Plans/Tools.md'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-085 - AC-MED17 Artifact Then Manifest Durability

```yaml
plan_unit_id: MGAC-085
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED17 requires successful media.generate calls to make payload bytes durable no later than the seglog result record that references them (SP-336, SP-337), include the required record fields including input_settlement and usage when available, and never leave a record referencing an unwritten payload after a failed or partial request. An artifact_missing rejection stores the attempted input ID as a rejection identifier.
gui_related: false
gui_classification_reason: The unit defines a testable acceptance criterion or contract assertion rather than direct GUI presentation.
split_recommended: true
depends_on:
- MGAC-027
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A successful media.generate call makes the payload bytes durable no later than the seglog result record that references them."
- "A failed or partial request leaves no record that references a payload that was not durably written."
- "The result record of a successful media.generate call carries the required fields including input_settlement, null for a request with no input refs, and usage only when usage is available."
- "An artifact_missing rejection stores the attempted input ID as its rejection identifier."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med17_artifact_then_manifest_durability
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED17
- artifact files before `manifest.json`
- schema_version
- request_id
- kind
- engine
- generated_at_utc
- artifacts[]
- usage
- failed or partial request
negative_constraints:
- A failed or partial request MUST NOT leave behind a record that references a payload that was not durably written.
compatibility_only_notes: []
stale_retired_dispositions:
- 'Amended 2026-10-31 (DL-270, SP-336, SP-337): the former order of artifact files before `manifest.json` is retired; a failed or partial request still must not leave a claim of success for data that was not durably written.'
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, PolicyRule:Decision_Policy.md§2'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-086 - AC-MED18 Picker Accessibility And Refresh Acceptance

```yaml
plan_unit_id: MGAC-086
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: AC-MED18 requires the capability picker to support keyboard navigation for disabled items, expose disabled-reason text to assistive technology, keep the missing-configuration footer pinned, and refresh after capability-affecting Settings/provider changes without clearing composer text.
gui_related: true
gui_classification_reason: The unit defines a testable GUI-facing capability picker, UI copy, accessibility, or account-plan presentation criterion.
split_recommended: true
depends_on:
- MGAC-058
- MGAC-060
- MGAC-064
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: media_acceptance_criteria_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: ac_med18_picker_accessibility_and_refresh_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- AC-MED18
- keyboard navigation
- disabled items
- assistive technology
- missing-configuration footer pinned
- refresh
- without clearing existing composer text
negative_constraints:
- Refresh must not clear existing composer text.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:capabilities.get, Invariant:INV-003, ContractName:Plans/FinalGUISpec.md'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-087 - Appendix A Slot Rule Mirror Items One Through Seven

```yaml
plan_unit_id: MGAC-087
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Appendix A mirrors slot extraction rules 1 through 7 for pre-processing, kind detection, precedence, model_override, count, aspect_ratio, and size/resolution without creating a second behavioral owner beyond the preceding MGAC slot-extraction units.
gui_related: false
gui_classification_reason: The unit defines deterministic media slot-extraction parsing behavior rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-033
- MGAC-034
- MGAC-035
- MGAC-036
- MGAC-037
- MGAC-038
- MGAC-039
- MGAC-040
- MGAC-041
- MGAC-042
- MGAC-043
- MGAC-044
- MGAC-045
- MGAC-046
- MGAC-047
- MGAC-048
- MGAC-049
- MGAC-050
- MGAC-051
- MGAC-052
- MGAC-053
- MGAC-054
- MGAC-055
- MGAC-056
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Regexes, examples, exact tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: duplicate_appendix_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: appendix_a_slot_rule_mirror_items_one_through_seven
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- Appendix A. Slot extraction rules (regex-ish, deterministic)
- 1) Pre-processing
- raw
- s_lower
- Controls-block regex
- Control token gate
- 2) kind detection
- 3) Precedence
- 4) model_override
- 5) count
- 6) aspect_ratio
- 7) size/resolution
- Do not treat bare numbers as size unless they are in controls block or trailing comma controls.
- 'Envelope mapping: size_px -> size; size_k -> size (2k=2048,4k=4096,8k=8192) plus resolution token; vres -> resolution for video and MUST NOT override size_k-derived resolution for image prompts.'
negative_constraints:
- Appendix A mirror text must not create a second behavioral owner for slot extraction rules.
- Bare numbers must not be treated as size unless they are in controls block or trailing comma controls.
- vres MUST NOT override size_k-derived resolution for image prompts.
compatibility_only_notes:
- Appendix A is a compact mirror of the preceding canonical slot extraction units; preceding PlanUnits remain the implementation-oriented ownership split.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media capability, generation, deterministic slot extraction, and media UI behavior while referenced owner docs retain their ContractRef boundaries.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, PolicyRule:Decision_Policy.md§2'
split_recommendation_reason: This unit covers one separable concern from the large Media_Generation_and_Capabilities-S0024 source span while the residual bridge preserves the unatomized remainder.
```

### MGAC-088 - Appendix A Duration Format And TTS Voice Mirror

```yaml
plan_unit_id: MGAC-088
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Appendix A mirrors duration, format, and TTS voice extraction rules without creating a second behavioral owner beyond MGAC-049, MGAC-050, and MGAC-051.
gui_related: false
gui_classification_reason: The unit preserves deterministic Appendix A slot-extraction mirror text rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-049
- MGAC-050
- MGAC-051
- MGAC-087
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Exact regexes, tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: duplicate_appendix_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: appendix_a_duration_format_voice_mirror
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- '8) duration (video/music only):'
- 'keyworded: (?i)\b(?:for|duration|length)\s*(?P<secs>\d{1,3}(?:\.\d+)?)\s*(?:s|sec|secs|second|seconds)\b'
- 'bare (only in controls block or trailing controls): (?i)\b(?P<secs2>\d{1,3}(?:\.\d+)?)\s*(?:s|sec|secs)\b'
- '9) format: (?i)\b(?:format|output|export|as)\s*[:=]?\s*(?P<fmt>png|jpg|jpeg|webp|gif|mp4|mov|wav|mp3|flac|pcm16)\b'
- '10) voice (tts):'
- 'voice id: (?i)\bvoice\s*[:=]\s*(?P<voice>[a-z0-9][a-z0-9 _\-]{0,32})\b'
- 'voice style: (?i)\bin\s+a[n]?\s+(?P<voice_style>[^,.;]{1,40})\s+voice\b'
negative_constraints:
- Appendix A mirror text must not create a second behavioral owner for slot extraction rules.
compatibility_only_notes:
- Appendix A is a compact mirror of the preceding canonical slot extraction units; the referenced MGAC dependencies remain the implementation-oriented ownership split.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media slot extraction and media capability behavior; Appendix A mirror units must not create a second behavioral owner beyond the corresponding implementation-oriented MGAC PlanUnits.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: This unit covers one separable Appendix A mirror concern from the final Media_Generation_and_Capabilities-S0024 tail.
```

### MGAC-089 - Appendix A Quality Seed And BPM Mirror

```yaml
plan_unit_id: MGAC-089
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Appendix A mirrors quality, seed, and bpm extraction, including the guard that bare descriptive adjectives in the creative prompt must not set quality, while implementation ownership remains with MGAC-052, MGAC-053, and MGAC-054.
gui_related: false
gui_classification_reason: The unit preserves deterministic Appendix A slot-extraction mirror text rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-052
- MGAC-053
- MGAC-054
- MGAC-087
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Exact regexes, tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: duplicate_appendix_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: appendix_a_quality_seed_bpm_mirror
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- '11) quality: (?i)\b(?P<qual>draft|standard|high)\b optional phrase mapping. Guard: set only when in controls block or quality-keyword phrase; bare descriptive adjectives in creative prompt MUST NOT set quality.'
- 'ContractRef: ToolID:media.generate, PolicyRule:Decision_Policy.md§2'
- '12) seed: (?i)\bseed\s*[:=]?\s*(?P<seed>\d{1,10})\b'
- '13) bpm: (?i)\b(?P<bpm>\d{2,3})\s*bpm\b|\bbpm\s*[:=]\s*(?P<bpm2>\d{2,3})\b'
- bare descriptive adjectives in creative prompt MUST NOT set quality
negative_constraints:
- Appendix A mirror text must not create a second behavioral owner for slot extraction rules.
- Bare descriptive adjectives in the creative prompt MUST NOT set quality.
compatibility_only_notes:
- Appendix A is a compact mirror of the preceding canonical slot extraction units; the referenced MGAC dependencies remain the implementation-oriented ownership split.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media slot extraction and media capability behavior; Appendix A mirror units must not create a second behavioral owner beyond the corresponding implementation-oriented MGAC PlanUnits.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, PolicyRule:Decision_Policy.md§2'
split_recommendation_reason: This unit covers one separable Appendix A mirror concern from the final Media_Generation_and_Capabilities-S0024 tail.
```

### MGAC-090 - Appendix A Negative Prompt Mirror

```yaml
plan_unit_id: MGAC-090
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: Appendix A mirrors negative_prompt extraction, explicit negative prompt parsing, avoid-clause collection, and explicit-plus-avoid dedupe preserving order, while implementation ownership remains with MGAC-055.
gui_related: false
gui_classification_reason: The unit preserves deterministic Appendix A slot-extraction mirror text rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-055
- MGAC-087
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Exact regexes, tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: duplicate_appendix_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: appendix_a_negative_prompt_mirror
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- '14) negative_prompt:'
- 'explicit: (?is)\bnegative\s+prompt\s*[:=]\s*(?P<neg>"[^"]{1,200}"|\''[^\'']{1,200}\''|[^,;\n]{1,200})'
- 'avoid-clauses (collect all): (?is)\b(?:without|no|avoid)\s+(?P<avoid>[^,.;\n]{1,80})'
- Combine explicit + avoid list (dedupe preserve order).
- negative_prompt
- dedupe preserve order
negative_constraints:
- Appendix A mirror text must not create a second behavioral owner for slot extraction rules.
compatibility_only_notes:
- Appendix A is a compact mirror of the preceding canonical slot extraction units; the referenced MGAC dependencies remain the implementation-oriented ownership split.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media slot extraction and media capability behavior; Appendix A mirror units must not create a second behavioral owner beyond the corresponding implementation-oriented MGAC PlanUnits.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: This unit covers one separable Appendix A mirror concern from the final Media_Generation_and_Capabilities-S0024 tail.
```

### MGAC-091 - Appendix A Prompt Cleaning Mirror

```yaml
plan_unit_id: MGAC-091
unit_type: requirement
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: 'Appendix A mirrors prompt cleaning after slot extraction: remove controls blocks and only matched control-keyword spans while preserving the remaining creative prompt, with implementation ownership remaining with MGAC-056.'
gui_related: false
gui_classification_reason: The unit preserves deterministic Appendix A slot-extraction mirror text rather than GUI presentation.
split_recommended: true
depends_on:
- MGAC-056
- MGAC-087
- MGAC-090
unblocks: []
acceptance_criteria:
- The covered source span remains losslessly available for exact-text audit.
- This behavior is addressable through this MGAC PlanUnit instead of broad MGAC-001 source-preserving coverage.
- Exact regexes, tokens, ContractRefs, negative constraints, owner boundaries, and source lineage remain traceable.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: duplicate_appendix_drift
reasoning_tier: standard
context_scope: media_generation_capabilities_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: appendix_a_prompt_cleaning_mirror
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- '15) prompt cleaning:'
- 'If controls block present: remove it.'
- Remove only matched spans introduced by control keywords (using/model/size/aspect/etc).
- Preserve remaining text as the creative prompt.
- controls block
- creative prompt
negative_constraints:
- Appendix A mirror text must not create a second behavioral owner for slot extraction rules.
- Prompt cleaning must preserve remaining text as the creative prompt.
compatibility_only_notes:
- Appendix A is a compact mirror of the preceding canonical slot extraction units; the referenced MGAC dependencies remain the implementation-oriented ownership split.
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md owns media slot extraction and media capability behavior; Appendix A mirror units must not create a second behavioral owner beyond the corresponding implementation-oriented MGAC PlanUnits.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs: []
split_recommendation_reason: This unit covers one separable Appendix A mirror concern from the final Media_Generation_and_Capabilities-S0024 tail.
```

### MGAC-001 - Media Generation Retired Source-Preserving Bridge

```yaml
plan_unit_id: MGAC-001
unit_type: compatibility_disposition
status: accepted
owner_doc: Plans/Media_Generation_and_Capabilities.md
canonical_text: MGAC-001 is retained only as retired migration-lineage compatibility after Phase 2B batch 091 fully handled Media_Generation_and_Capabilities-S0024 with MGAC-043 through MGAC-091 plus structural/reference dispositions. It must not re-own product behavior or broad source-preserving implementation coverage.
gui_related: false
gui_classification_reason: The live unit is retired migration-lineage compatibility, not GUI/product behavior; GUI-related source content is carried by the fine-grained MGAC PlanUnits and coverage_map proof.
split_recommended: false
depends_on:
- MGAC-043
- MGAC-044
- MGAC-045
- MGAC-046
- MGAC-047
- MGAC-048
- MGAC-049
- MGAC-050
- MGAC-051
- MGAC-052
- MGAC-053
- MGAC-054
- MGAC-055
- MGAC-056
- MGAC-057
- MGAC-058
- MGAC-059
- MGAC-060
- MGAC-061
- MGAC-062
- MGAC-063
- MGAC-064
- MGAC-065
- MGAC-066
- MGAC-067
- MGAC-068
- MGAC-069
- MGAC-070
- MGAC-071
- MGAC-072
- MGAC-073
- MGAC-074
- MGAC-075
- MGAC-076
- MGAC-077
- MGAC-078
- MGAC-079
- MGAC-080
- MGAC-081
- MGAC-082
- MGAC-083
- MGAC-084
- MGAC-085
- MGAC-086
- MGAC-087
- MGAC-088
- MGAC-089
- MGAC-090
- MGAC-091
unblocks: []
acceptance_criteria:
- MGAC-001 no longer uses node_compile_hint.mode source_preserving_planunit after Phase 2B batch 091.
- Media_Generation_and_Capabilities-S0024 product coverage is owned by MGAC-043 through MGAC-091 or explicit structural/reference dispositions.
- MGAC-001 remains only to preserve migration lineage for the former source-preserving bridge.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this retired bridge.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: migration_lineage
reasoning_tier: standard
context_scope: residual_plan_standardization
implementation_surfaces:
- Plans/Media_Generation_and_Capabilities.md
node_compile_hint:
  mode: source_preserving_bridge_retired
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Media_Generation_and_Capabilities-S0024
preserved_exact_tokens:
- MGAC-001
- Media Generation Residual Source-Preserving Bridge
- References
- Owner / Consumer Map
- PlanUnits
- Migration Coverage
- source_preserving_bridge_retired
negative_constraints:
- MGAC-001 must not re-own Media_Generation_and_Capabilities-S0001 through S0024 after Phase 2B batch 091.
- Retired bridge lineage must not be treated as implementation-ready product coverage.
- The retired bridge must not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.
compatibility_only_notes:
- MGAC-001 is compatibility-only migration lineage for the retired source-preserving bridge.
- The original source text remains auditably preserved by span_map, coverage_map, and the fine-grained MGAC PlanUnits.
stale_retired_dispositions:
- The former broad source-preserving bridge is retired; product behavior is carried by fine-grained MGAC PlanUnits.
owner_boundary_notes:
- Plans/Media_Generation_and_Capabilities.md remains owner for media/capability behavior while referenced owner docs keep their ContractRef boundaries; MGAC-001 no longer owns product behavior.
owner_hints:
- Plans/Media_Generation_and_Capabilities.md
preserved_contractrefs:
- 'ContractRef: ToolID:media.generate, PolicyRule:Decision_Policy.md§2'
- 'ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md'
split_recommendation_reason: No split remains for the retired bridge; product coverage has been atomized or structurally dispositioned.
```
