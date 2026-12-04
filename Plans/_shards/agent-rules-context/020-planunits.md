# Shard 020: PlanUnits

Source: `Plans/agent-rules-context.md`

Source lines: L310-L2413

Source SHA256: `ab8c09fa7c4316d6bc74c428770bc29ee668417eae40ff11d452238f5ad5b3d0`

---

## PlanUnits

### ARC-001 - Application- and Project-Level Agent Rules Retired Source-Preserving Bridge

```yaml
plan_unit_id: ARC-001
unit_type: compatibility_disposition
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: ARC-001 is retired to migration-lineage-only compatibility disposition after Phase 2B batch 114 because agent-rules-context-S0001
  through S0046 are covered by ARC-002 through ARC-035 or explicit structural, retired, and migration-coverage dispositions.
  ARC-001 no longer carries source_preserving_planunit compile mode and must not own product coverage.
gui_related: false
gui_classification_reason: The live unit is retired migration-lineage compatibility only; GUI-related source coverage is carried
  by fine-grained agent-rules-context PlanUnits and coverage_map proof.
split_recommended: false
depends_on:
- ARC-002
- ARC-003
- ARC-004
- ARC-005
- ARC-006
- ARC-007
- ARC-008
- ARC-009
- ARC-010
- ARC-011
- ARC-012
- ARC-013
- ARC-014
- ARC-015
- ARC-016
- ARC-017
- ARC-018
- ARC-019
- ARC-020
- ARC-021
- ARC-022
- ARC-023
- ARC-024
- ARC-025
- ARC-026
- ARC-027
- ARC-028
- ARC-029
- ARC-030
- ARC-031
- ARC-032
- ARC-033
- ARC-034
- ARC-035
unblocks: []
acceptance_criteria:
- ARC-001 no longer uses node_compile_hint.mode source_preserving_planunit after Phase 2B batch 114.
- agent-rules-context-S0001 through S0046 coverage is owned by ARC-002 through ARC-035 or explicit structural, retired, and
  migration-coverage dispositions.
- ARC-001 remains only to preserve migration lineage for the former source-preserving bridge.
- The retired bridge does not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: migration_lineage
reasoning_tier: standard
context_scope: residual_plan_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: source_preserving_bridge_retired
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0045
preserved_exact_tokens:
- ARC-001
- Application- and Project-Level Agent Rules -- Plan Source-Preserving PlanUnit
- source_preserving_planunit
- source_preserving_bridge_retired
- PlanUnits
- Migration Coverage
- Original hash
negative_constraints:
- ARC-001 must not re-own agent-rules-context-S0001 through S0046 after Phase 2B batch 114.
- ARC-001 must not use node_compile_hint.mode=source_preserving_planunit.
- Retired bridge lineage must not be treated as implementation-ready product coverage.
- The retired bridge must not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.
compatibility_only_notes:
- ARC-001 remains only as a retired source-preserving bridge audit record for migration lineage.
- The token source_preserving_planunit is preserved for audit compatibility only and is not the node compile mode.
stale_retired_dispositions:
- The former ARC-001 residual source-preserving bridge is retired by Phase 2B batch 114.
owner_boundary_notes:
- Fine-grained PlanUnits ARC-002 through ARC-035 carry product/source coverage for agent-rules-context-S0001 through S0043;
  S0044 and S0046 are structural/metadata dispositions.
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-002 - Compliance And Plan Document Boundary

```yaml
plan_unit_id: ARC-002
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: The document preserves the Application- and Project-Level Agent Rules plan title, compliance with DRY and
  Contracts references, Puppet Master naming, deterministic defaults, PLAN DOCUMENT ONLY status, no code changes, two durable
  rule scopes, and a single rules pipeline consumed by orchestrator, interview, and Assistant.
gui_related: false
gui_classification_reason: This unit covers document governance and rules-pipeline scope, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: compliance_and_plan_document_boundary
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: compliance_and_plan_document_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0001
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0002
preserved_exact_tokens:
- Application- and Project-Level Agent Rules -- Plan
- PLAN DOCUMENT ONLY
- No code changes
- Puppet Master
- two durable rule scopes
- Application (Puppet Master) level
- Project level
- single rules pipeline
- orchestrator
- interview
- Assistant
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, Gate:GATE-004, Gate:GATE-009, Invariant:INV-010'
```

### ARC-003 - Rewrite Rules Provenance

```yaml
plan_unit_id: ARC-003
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: Rewrite alignment preserves that providers, tool policy, and the agent loop MUST consume the same single rules
  pipeline output, no API keys now means no API keys except Gemini, and OpenCode-style determinism requires reproducible rules
  injection with rules_application_sha256 and rules_project_sha256 in the run.started payload.
gui_related: false
gui_classification_reason: This unit covers rewrite, provenance, and event metadata rules, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "For the same invocation, the provider, tool policy and agent loop consume the output of the same rules pipeline."
- "For a run with readable application and Project rules, run.started records rules_application_sha256 and rules_project_sha256."
- "Repeating successful rules assembly with the same request, work Computer, scope, settings, scoped instruction files and original source revisions yields the same injected rules block."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: rewrite_rules_provenance
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: rewrite_rules_provenance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0003
preserved_exact_tokens:
- Rewrite alignment (2026-02-21)
- single rules pipeline
- No API keys
- no API keys **except Gemini**
- subscription-backed API key allowed
- OpenCode-style determinism
- rules_application_sha256
- rules_project_sha256
- run.started
- seglog ledger
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/Crosswalk.md'
- 'ContractRef: ContractName:Plans/rewrite-tie-in-memo.md, Invariant:INV-002'
- 'ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md#EventRecord'
```

### ARC-004 - Two Durable Rule Scopes

```yaml
plan_unit_id: ARC-004
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: >-
  Every Puppet Master invocation uses the DRY single rules pipeline. Application rules consume the
  Everywhere source plus the work Computer's applicable application context even when
  project_path=None; Project-level rules are included only for the exact bound Project. Computer
  context is not a Project identity or a new node/attempt rule hierarchy. ARC-008 keeps
  application-instruction precedence; Settings layering resolves behavior/source choices without
  reversing that priority. Any failure to open, read, or decode as valid UTF-8 either
  app.agent_rules.application_markdown or the work Computer's applicable application context fails
  closed with application_rules_unreadable and never yields a usable partial application block.
gui_related: false
gui_classification_reason: This unit covers durable rules scope and injection policy, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Every Puppet Master invocation uses the DRY single rules pipeline."
- "Application rules consume the Everywhere source plus the work Computer's applicable application context even when project_path=None."
- "Project-level rules are included only for the exact bound Project, so no other Project's rules reach the run."
- "Computer context is not a Project identity and not a new node or attempt rule hierarchy."
- "If the Everywhere application rules source or work Computer’s applicable context cannot be opened, read or decoded as UTF-8, rules assembly returns application_rules_unreadable and no usable partial application block."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: two_durable_rule_scopes
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: two_durable_rule_scopes
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0004
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-b; N12/N25
- 'Jared, 2026-11-03: "I approve the outstanding questions with their recommended settings."'
preserved_exact_tokens:
- Executive Summary
- Application-level rules (Puppet Master)
- Project-level rules
- Always use Context7 MCP.
- Always use DRY Method.
- every agent, everywhere
- every agent that works on that project
- single rules pipeline
- DRY
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules, PolicyRule:Decision_Policy.md§4'
- 'ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7'
```

### ARC-005 - Cross-Doc Rules Ownership

```yaml
plan_unit_id: ARC-005
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: Relationship to Other Plans preserves that orchestrator, interview, and Assistant consume the shared rules
  block without duplicating rule content; AGENTS.md may seed default application rules while long-term application rules remain
  configurable, and Prompt_Pipeline plus Provider_Stream_Mapping_External_Reference_A2A are consumed rather than re-owned.
gui_related: false
gui_classification_reason: This unit records cross-doc ownership and consumer boundaries, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: cross_doc_rules_ownership
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: cross_doc_rules_ownership
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0005
preserved_exact_tokens:
- Relationship to Other Plans
- two-tier-rules-model
- Plans/orchestrator-subagent-integration.md
- Plans/interview-subagent-integration.md
- Plans/assistant-chat-design.md
- AGENTS.md
- Always use Context7 MCP.
- configurable
- Plans/Prompt_Pipeline.md
- Plans/Provider_Stream_Mapping_External_Reference_A2A.md
- does not re-own
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Rules-context assembly consumes Prompt Pipeline and external A2A mapping references; this doc does not re-own either contract.
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/interview-subagent-integration.md,
  ContractName:Plans/assistant-chat-design.md'
```

### ARC-006 - Application Rules Storage

```yaml
plan_unit_id: ARC-006
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: Application-Level Rules apply to every agent run under Puppet Master, regardless of Assistant, Interview,
  Orchestrator, or delegated child run; they serve global policies, store in redb settings key app.agent_rules.application_markdown,
  and bootstrap from the Puppet Master repo AGENTS.md when empty.
gui_related: false
gui_classification_reason: This unit covers storage and scope for application rules, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: application_rules_storage
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: application_rules_storage
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0006
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0007
preserved_exact_tokens:
- Rule Scope Model
- Application-Level Rules (Puppet Master)
- every agent run under Puppet Master
- Assistant
- Interview
- Orchestrator
- delegated child run
- global policies
- redb settings key
- app.agent_rules.application_markdown
- Bootstrap
- AGENTS.md
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-007 - Project Rules Storage

```yaml
plan_unit_id: ARC-007
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: Project-Level Rules apply to every agent invocation against a selected project/workspace, carry project-specific
  conventions, tooling expectations, and non-obvious constraints, and store at <project_root>/.puppet-master/project-rules.md.
gui_related: false
gui_classification_reason: This unit covers storage and scope for project rules, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: project_rules_storage
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: project_rules_storage
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0008
preserved_exact_tokens:
- Project-Level Rules
- selected project/workspace
- project-specific conventions
- tooling expectations
- non-obvious constraints
- <project_root>/.puppet-master/project-rules.md
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-008 - Rule Precedence Boundary

```yaml
plan_unit_id: ARC-008
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: >-
  Rule order and precedence preserves that application rules are always included first, project rules
  are included only when project context exists, application rules win over project rules on conflict,
  and node/work-package/attempt-specific context is not another rules layer because it belongs to Work
  Bundle and Memory Bundle. Everywhere and Computer application context remain within the application
  block; the Settings value resolver's narrower-wins policy cannot make Project instructions override
  that block. Conversion performs a fresh rules assembly and drops inapplicable source-Project/sidecar
  context.
gui_related: false
gui_classification_reason: This unit covers precedence and context-layer boundaries, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Application rules are always included first, and Project rules are included only when a project context exists."
- "Application rules win over Project rules on conflict, so the Settings value resolver's narrower-wins policy cannot make Project instructions override the application block."
- "Node, work-package or attempt-specific context is not another rules layer, because it belongs to the Work Bundle and the Memory Bundle."
- "A conversion performs a fresh rules assembly, so the previous Project's rules and inapplicable sidecar context are absent from the converted run's rules block."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: rule_precedence_boundary
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: rule_precedence_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0009
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-b; N12/N25
- 'Jared, 2026-11-03: "I approve the outstanding questions with their recommended settings."'
preserved_exact_tokens:
- Order and precedence
- Application rules are always included first.
- Project rules are included when a project context exists.
- Application rules win over project rules on conflict.
- Node/work-package/attempt-specific context is **not** another rules layer
- Work Bundle
- Memory Bundle
negative_constraints:
- Node/work-package/attempt-specific context is not another rules layer.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Contracts_V0.md,
  ContractName:AGENTS.md'
```

### ARC-009 - Single Rules Pipeline API

```yaml
plan_unit_id: ARC-009
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: >-
  Feeding rules into every agent uses one rules pipeline API, get_agent_rules_context(request:
  &AgentRulesContextRequest) -> AgentRulesContextResult (the locked function contract and typed request in FABLE
  Deferred Action Concrete Repair Addendum - 2026-07-08), whose formatted_block_ref names one formatted Application
  rules plus Project rules block; the earlier example get_agent_rules_context(application_config, project_path:
  Option<&Path>) -> String illustrates that formatted text only and is not a second signature. Orchestrator, Interview,
  and Assistant all call it with their project context and avoid copy-pasting Context7 or DRY into multiple prompt
  builders. The scope-aware input also names the actual work Computer, application/thread identity, source revisions,
  and resolved budget policy inputs (computer_id, thread_id or run_id, source_revisions[], max_bytes,
  warn_threshold_bytes, strict_mode); project_path=None omits Project rules only. App sidecars use
  the owned app thread/run area. Conversion re-resolves future context with lineage and never leaks unrelated-run
  journals.
gui_related: false
gui_classification_reason: This unit covers prompt assembly API and callers, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Orchestrator, Interview and Assistant use the same get_agent_rules_context request API for prompt assembly, with no separate prompt-builder copy of Context7 or DRY."
- "For a successful Project-bound request with both rule sources present, formatted_block_ref identifies the assembled Application and Project rules block."
- "On any rules assembly error, formatted_block_ref is null, byte_count is zero and the caller refuses dispatch with the first error code."
- "Conversion re-resolves the context used for future dispatches and excludes unrelated runs' journals from it."
- "For a successful app request with project_path=None and applicable Application rules, the block retains the Application rules and omits Project rules."
- "Orchestrator, Interview and Assistant put the resolved max_bytes, warn_threshold_bytes and strict_mode in the shared AgentRulesContextRequest used for prompt assembly."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: single_rules_pipeline_api
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: single_rules_pipeline_api
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0010
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0011
- projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-b; N12/N25
- 'Jared, 2026-11-03: "I approve the outstanding questions with their recommended settings."'
preserved_exact_tokens:
- Feeding Rules Into Every Agent
- Single Rules Pipeline (DRY)
- 'get_agent_rules_context(application_config, project_path: Option<&Path>) -> String'
- Application rules
- Project rules
- Orchestrator
- Interview
- Assistant
- Context7
- DRY
negative_constraints:
- Rule content must not be copied into multiple prompt builders.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs:
- 'ContractRef: Primitive:DRYRules'
- 'ContractRef: ContractName:Plans/DRY_Rules.md, ContractName:Plans/Prompt_Pipeline.md'
```

### ARC-010 - Deterministic Prepend Injection

```yaml
plan_unit_id: ARC-010
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: 'Rules injection location is deterministic: prepend the combined rules block to the main user prompt for every
  agent invocation, with AutoDecision Prepend-only and no reliance on platform-specific system-prompt flags.'
gui_related: false
gui_classification_reason: This unit covers deterministic prompt injection, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: deterministic_prepend_injection
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: deterministic_prepend_injection
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0012
preserved_exact_tokens:
- Where in the Prompt
- Injection location (deterministic)
- Prepend the combined rules block
- main (user) prompt
- 'AutoDecision: Prepend-only; do not rely on platform-specific system-prompt flags.'
negative_constraints:
- Do not rely on platform-specific system-prompt flags.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs:
- 'ContractRef: PolicyRule:Decision_Policy.md§2, Primitive:DRYRules'
```

### ARC-011 - Instructions Editor Reconciliation

```yaml
plan_unit_id: ARC-011
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: >-
  Configuration and GUI preserves the in-app instructions editor requirements: the editor writes the
  same runtime-consumed project rules and instruction files, shows canonical path and scope, keeps
  project rules at .puppet-master/project-rules.md unless explicitly updated, must not create a
  shadow instruction source unread by the rules pipeline, and shows save, validation, lint, and
  dirty-state feedback while exposing Application rules and Project rules surfaces. Rules for every
  project and Rules for this project live in Settings > Personas & Crews > Defaults > Standing
  instructions (Jared: "Keep them there", 2026-11-12, 8:12 AM EST), with the same runtime-consumed
  application/project sources, no shadow editor or store.
gui_related: true
gui_classification_reason: This unit covers in-app editor UI, settings panels, tooltips, validation, lint, and dirty-state
  feedback.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
  - "Covered source spans remain losslessly available for exact-text audit."
  - "The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge."
  - "Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their own contracts."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
  - "Both named rule editors remain in Settings > Personas & Crews > Defaults > Standing instructions and preserve their existing canonical writer/path/permission behavior."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: instructions_editor_reconciliation
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: instructions_editor_reconciliation
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0013
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0014
- "DL-475 follow-up; verified Ember Memory round, 2026-11-12"
preserved_exact_tokens:
- Configuration and GUI (Planning Only)
- In-app instructions editor reconciliation
- canonical path and scope
- .puppet-master/project-rules.md
- shadow instruction source
- save, validation, lint, and dirty-state feedback
- Application rules
- Project rules
- Settings or Config
- Tooltip
- Project settings
- Project rules tab/panel
negative_constraints:
- The editor must not create a shadow instruction source that the rules pipeline does not read.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- The GUI editor must write the same storage consumed by the runtime rules pipeline.
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/FileManager.md'
```

### ARC-012 - Rule Layer Summary Table

```yaml
plan_unit_id: ARC-012
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: 'The Summary Table preserves the two layers: Application scope is every agent everywhere, stored in redb settings
  namespace key app.agent_rules.application_markdown, and fed to every orchestrator, interview, and Assistant invocation;
  Project scope is every agent on that project, stored at .puppet-master/project-rules.md, and fed to every invocation with
  a current project.'
gui_related: false
gui_classification_reason: This unit covers tabular rules-layer summary, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: rule_layer_summary_table
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: rule_layer_summary_table
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0015
preserved_exact_tokens:
- Summary Table
- Application
- Every agent, everywhere
- redb settings
- settings namespace key
- app.agent_rules.application_markdown
- Project
- .puppet-master/project-rules.md
- Every invocation that has a current project
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-013 - Non-GUI Implementation Hooks

```yaml
plan_unit_id: ARC-013
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: >-
  Implementation hooks define storage for application and project rules and require one shared rules pipeline,
  get_agent_rules_context(request: &AgentRulesContextRequest) -> AgentRulesContextResult (the locked function contract
  and typed request in FABLE Deferred Action Concrete Repair Addendum - 2026-07-08), that loads application rules
  (app.agent_rules.application_markdown) and the work Computer's applicable application context, optionally loads
  project rules when project_path is set, enforces the request's resolved max_bytes, warn_threshold_bytes, and
  strict_mode, fails closed on unreadable application, Computer, or project sources, returns one formatted string
  through formatted_block_ref when errors[] is empty, and is called by Orchestrator, Interview, and Assistant prompt
  builders, each refusing its dispatch with the first error code when errors[] is not empty.
gui_related: false
gui_classification_reason: This unit covers storage and backend prompt assembly hooks, not GUI presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "The shared rules pipeline loads application rules and the work Computer's applicable application context, and loads project rules only when project_path is set."
- "When errors[] is empty, the shared pipeline returns a typed result whose formatted_block_ref identifies the assembled rules block."
- "Orchestrator, Interview and Assistant prompt builders each refuse their dispatch with the first error code when errors[] is not empty."
- "If a bound Project's rules file exists but cannot be read or decoded as UTF-8, the shared pipeline returns project_rules_unreadable and no formatted block for dispatch."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: non_gui_implementation_hooks
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: non_gui_implementation_hooks
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0016
preserved_exact_tokens:
- Implementation Hooks (Planning Only)
- Define storage
- redb settings
- app.agent_rules.application_markdown
- <project_root>/.puppet-master/project-rules.md
- Rules pipeline
- get_agent_rules_context(app_config, project_path)
- Orchestrator
- Interview
- Assistant
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs:
- 'ContractRef: SchemaID:Spec_Lock.json#locked_decisions.storage, ContractName:Plans/storage-plan.md'
```

### ARC-014 - Rules Settings GUI Hook

```yaml
plan_unit_id: ARC-014
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: Implementation hooks require GUI exposure of Application rules and Project rules when a project is selected
  in Settings/Config, persisted and read through the same storage used by the rules pipeline.
gui_related: true
gui_classification_reason: This unit explicitly covers Settings/Config GUI controls for rules editing.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: rules_settings_gui_hook
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: rules_settings_gui_hook
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0016
preserved_exact_tokens:
- GUI
- Application rules
- Project rules
- project selected
- Settings/Config
- persist and read via the same storage
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs:
- 'ContractRef: SchemaID:Spec_Lock.json#locked_decisions.storage, ContractName:Plans/storage-plan.md'
```

### ARC-015 - Instruction Bundle Assembly

```yaml
plan_unit_id: ARC-015
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: 'Instruction Bundle Integration preserves that durable rules remain user-editable source
  text while each agent invocation assembles Application rules, Project rules, and scoped AGENTS.md in
  that order; the rules pipeline emits rules content only, does not inject attempt journals, parent summaries,
  or assistant-only memory, and must not infer cache behavior from rule text or model-id heuristics. DL-475
  changes memory readers, not the rules pipeline: Crews, reviews and the chat assistant''s other helpers
  may read the current Project''s notes and the same user''s personal Every project notes, read-only under
  current actor/source/phase permissions. No helper-owned memory, other-Project access or private app-thread
  access follows. Summaries and handoffs inherit restrictions; paraphrase cannot widen them.'
gui_related: false
gui_classification_reason: This unit covers instruction assembly and provider/cache ownership boundaries, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Durable rules stay user-editable source text while each agent invocation assembles Application rules, Project rules and the scoped AGENTS.md in that order."
- "The rules pipeline emits rules content only, so it injects no attempt journal, parent summary or assistant-only memory."
- "A helper reading the current Project's notes or the same user's personal Every project notes does so read-only under current actor, source and phase permissions."
- "The rules pipeline does not infer cache behavior from rule text or from model-id heuristics."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: instruction_bundle_assembly
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: instruction_bundle_assembly
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0017
- DL-475; Jared 2026-11-11, quiet Memory and Goals rulings, settings batch 2
preserved_exact_tokens:
- Instruction Bundle Integration (Application + Project + Scoped `AGENTS.md`)
- Instruction Bundle order
- Application rules
- Project rules
- Scoped `AGENTS.md`
- Assistant memory
- Attempt Journal
- Parent Summary
- MUST NOT masquerade as rules text
- copilot_cache_control
- Anthropic-like cache-marker eligibility
- closest scope wins
- deduplicated deterministically
- context.fileName
- Gemini
negative_constraints:
- Assistant memory, Attempt Journal, and Parent Summary are separate memory/context injectors and MUST NOT masquerade as rules
  text.
- The rules pipeline must not infer cache behavior from rule text or model-id heuristics.
compatibility_only_notes:
- The durable rules pipeline remains the user-editable source of rules text, while every invocation assembles a deterministic
  Instruction Bundle instead of relying on legacy injector naming.
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md#InstructionBundleAssembly, ContractName:Plans/assistant-memory-subsystem.md,
  ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/interview-subagent-integration.md'
```

### ARC-016 - Feature Spec Runtime Purpose

```yaml
plan_unit_id: ARC-016
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: The verbatim feature spec purpose defines deterministic, low-bloat context management for Puppet Master node-graph
  runtime over run/work-package -> node -> attempt and is a product requirement for the finished application, not a description
  of the current repo layout.
gui_related: true
gui_classification_reason: The source span is marked GUI-related in the migration map and anchors later product GUI/context-injection
  requirements.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: feature_spec_runtime_purpose
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: feature_spec_runtime_purpose
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0018
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0019
preserved_exact_tokens:
- FeatureSpecVerbatim
- Feature Spec (Verbatim)
- Purpose
- deterministic, low-bloat context management
- run/work-package -> node -> attempt
- product requirement
- not a description of the current repo layout
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-017 - Context Goals And Defaults

```yaml
plan_unit_id: ARC-017
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: The context-management goals preserve fresh context per attempt with durable learning, deterministic bundle
  assembly that minimizes token waste, short relevant scoped AGENTS.md, default ON Parent Summary, default ON scoped AGENTS.md
  beyond top-level, default ON Attempt Journal, and controlled promotion of stable learnings into the nearest appropriate
  AGENTS.md.
gui_related: false
gui_classification_reason: This unit covers context-management goals and defaults, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: context_goals_and_defaults
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: context_goals_and_defaults
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0020
preserved_exact_tokens:
- Goals
- Fresh context per attempt with durable learning.
- Deterministic bundle assembly
- Scoped instructions (`AGENTS.md`)
- Parent Summary (default ON)
- Scoped `AGENTS.md` beyond top-level (default ON)
- Attempt Journal (default ON)
- Controlled promotion
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-018 - Durable Instruction Files

```yaml
plan_unit_id: ARC-018
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: 'Artifact Types define AGENTS.md as a durable instruction file that applies to the subtree rooted at the containing
  directory and follows the lightness rule: short invariants, constraints, and non-obvious conventions only.'
gui_related: false
gui_classification_reason: This unit covers durable instruction file semantics, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: durable_instruction_files
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: durable_instruction_files
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0021
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0022
preserved_exact_tokens:
- Artifact Types (SSOT Definitions)
- A) Instruction Files (Durable)
- AGENTS.md
- Scope
- subtree rooted at the directory containing it
- Lightness rule
- short invariants, constraints, and non-obvious conventions only
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-019 - Attempt Journal Contract

```yaml
plan_unit_id: ARC-019
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: Attempt Journal is an ephemeral per-node-attempt artifact named attempt_journal.md or structured equivalent,
  stored in PM sidecar state for the relevant node scope, used to prevent repeated failed attempts, and only the most recent
  journal for the same node lineage is injected into the next attempt when enabled.
gui_related: false
gui_classification_reason: This unit covers attempt memory artifact semantics, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Attempt Journal stays ephemeral and per node attempt, named attempt_journal.md or a structured equivalent, and stored in PM sidecar state for the node scope."
- "Only the most recent journal for the same node lineage is injected into the next attempt when the journal is enabled."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: attempt_journal_contract
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: attempt_journal_contract
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0023
preserved_exact_tokens:
- B) Attempt Journal (Ephemeral, per node attempt)
- attempt_journal.md
- structured equivalent
- PM sidecar state
- prevent repeated failed attempts
- most recent journal
- same node lineage
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-020 - Parent Summary Contract

```yaml
plan_unit_id: ARC-020
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: Parent Summary is an ephemeral per-handoff artifact named parent_summary.md with a 5-10 line hard cap and
  is injected into attempt context when enabled.
gui_related: false
gui_classification_reason: This unit covers parent summary artifact semantics, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: parent_summary_contract
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: parent_summary_contract
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0024
preserved_exact_tokens:
- C) Parent Summary (Ephemeral, per handoff)
- parent_summary.md
- 5–10 lines hard cap
- injected into attempt context when enabled
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-021 - Promotion Contract

```yaml
plan_unit_id: ARC-021
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: 'Promotion is controlled and optional: stable, reusable learnings move into the nearest appropriate AGENTS.md
  only when the learning is non-obvious, stable, and scope-relevant.'
gui_related: false
gui_classification_reason: This unit covers promotion policy, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Promotion is controlled and optional: a learning moves into the nearest AGENTS.md only when it is non-obvious, stable and scope-relevant."
- "A learning that is not stable or not scope-relevant stays out of that AGENTS.md, so promotion does not grow the file with it."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: promotion_contract
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: promotion_contract
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0025
preserved_exact_tokens:
- D) Promotion (Controlled, optional)
- stable, reusable learnings
- nearest appropriate `AGENTS.md`
- non-obvious
- stable
- scope-relevant
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-022 - Deterministic Bundle Cone

```yaml
plan_unit_id: ARC-022
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: Context Assembly Semantics require Puppet Master to construct explicit Instruction Bundle,
  Work Bundle, and Memory Bundle for each agent run; Instruction Bundle includes top-level and scoped
  AGENTS.md with closest-scope precedence and deterministic deduplication; Work Bundle contains only current
  node/attempt objective, acceptance criteria, inputs, allowed tools, and explicit constraints; Memory
  Bundle injects bounded Attempt Journal and/or Parent Summary only when enabled and keeps Assistant-only
  memory out of unrelated runs. DL-475 permits a separate bounded supported Memory contribution to authorized
  helper runs under AMS-026, without folding it into written Instructions or turning child coordination
  into helper-owned memory. Crews, reviews and the chat assistant's other helpers may read the current
  Project's notes and the same user's personal Every project notes, read-only under current actor/source/phase
  permissions. No helper-owned memory, other-Project access or private app-thread access follows. Summaries
  and handoffs inherit restrictions; paraphrase cannot widen them.
gui_related: false
gui_classification_reason: This unit covers runtime context assembly and bundle semantics, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Each agent run gets an explicit Instruction Bundle, Work Bundle and Memory Bundle built for it."
- "The Instruction Bundle includes the top-level and scoped AGENTS.md with closest-scope precedence and deterministic deduplication."
- "The Work Bundle holds only the current node or attempt objective, acceptance criteria, inputs, allowed tools and explicit constraints."
- "The Memory Bundle injects a bounded Attempt Journal or Parent Summary only when enabled and keeps Assistant-only memory out of unrelated runs."
- "A helper may read the current Project's notes and the same user's personal Every project notes read-only under current actor, source and phase permissions, and it gets no other-Project or private app-thread notes, a restriction its summaries and handoffs inherit."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: deterministic_bundle_cone
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: deterministic_bundle_cone
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0026
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0027
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0028
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0029
- DL-475; Jared 2026-11-11, quiet Memory and Goals rulings, settings batch 2
preserved_exact_tokens:
- Context Assembly Semantics (Deterministic Cone)
- Instruction Bundle
- Work Bundle
- Memory Bundle
- top-level `AGENTS.md`
- closest-scope precedence
- deterministic deduplication
- objective
- acceptance criteria
- inputs
- allowed tools
- explicit constraints
- Assistant-only memory remains Assistant-only
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-023 - Visibility Rules

```yaml
plan_unit_id: ARC-023
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: Visibility Rules preserve that coordinating runs/packages see coordinating objectives and summaries, node
  execution sees the current node objective, scoped instruction chain, and node-relevant memory only, delegated child attempts
  inherit the same Instruction Bundle ordering plus child-specific Work/Memory Bundles, and verification/review attempts use
  the same assembly semantics without reintroducing deprecated execution-hierarchy vocabulary.
gui_related: false
gui_classification_reason: This unit covers runtime visibility and assembly boundaries, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A coordinating run or package sees coordinating objectives and summaries, while node execution sees the current node objective, the scoped instruction chain and node-relevant memory only."
- "A delegated child attempt inherits the same Instruction Bundle ordering plus child-specific Work and Memory Bundles."
- "Verification and review attempts use the same assembly semantics without reintroducing deprecated execution-hierarchy vocabulary."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: visibility_rules
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: visibility_rules
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0030
preserved_exact_tokens:
- Visibility Rules
- coordinating runs/packages
- coordinating objectives and summaries
- node execution
- delegated child attempts
- same Instruction Bundle ordering
- verification/review attempts
- deprecated execution-hierarchy vocabulary
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions:
- Verification/review attempts use the same assembly semantics; they do not reintroduce deprecated execution-hierarchy vocabulary.
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/DRY_Rules.md'
```

### ARC-024 - Coordinating Visibility Examples

```yaml
plan_unit_id: ARC-024
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: Visibility examples preserve that coordinating runs and work-package coordinators see application/project
  rules plus scoped instruction chain, run/work-package objectives and acceptance criteria, and bounded coordination/package
  summaries rather than every child attempt journal or unrelated node-attempt journals by default.
gui_related: false
gui_classification_reason: This unit covers examples for coordination visibility, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "A coordinating run or work-package coordinator sees application and project rules plus the scoped instruction chain, the run and work-package objectives and acceptance criteria, and bounded coordination or package summaries."
- "That coordinator does not see every child attempt journal or unrelated node-attempt journals by default."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: coordinating_visibility_examples
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: coordinating_visibility_examples
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0031
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0032
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0033
preserved_exact_tokens:
- Visibility examples (coordinating run → work package → node → attempt)
- Coordinating run sees
- Work-package coordinator sees
- application/project rules
- scoped instruction chain
- run and work-package objectives / acceptance criteria
- not every child attempt journal by default
- not unrelated node-attempt journals
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-025 - Node And Attempt Visibility Examples

```yaml
plan_unit_id: ARC-025
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: Node and attempt visibility examples preserve that node execution sees top-level plus applicable scoped instruction
  chain, node objectives and acceptance criteria, and node-relevant memory only; attempt execution sees the same applicable
  instruction chain, exact attempt objective plus acceptance criteria, latest attempt journal and parent summary when enabled,
  and excludes unrelated branches, long histories, and parent full reasoning by default.
gui_related: false
gui_classification_reason: This unit covers examples for node/attempt context visibility, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Node execution sees the top-level plus applicable scoped instruction chain, the node objectives and acceptance criteria, and node-relevant memory only."
- "Attempt execution sees the same applicable instruction chain, this attempt's exact objective plus acceptance criteria, and the latest attempt journal and parent summary when enabled."
- "Attempt execution excludes unrelated branches, long histories and the parent's full reasoning by default."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: node_and_attempt_visibility_examples
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: node_and_attempt_visibility_examples
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0034
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0035
preserved_exact_tokens:
- Node execution sees
- Attempt execution sees
- node objectives / acceptance criteria
- node-relevant memory only
- this attempt's exact objective + acceptance criteria
- latest attempt journal
- parent summary
- Excludes
- unrelated branches
- long histories
- parent full reasoning by default
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-026 - Sidecar Workspace Storage

```yaml
plan_unit_id: ARC-026
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: Workspace and Storage behavior stores artifacts in a sidecar workspace by default to avoid polluting user
  repos, support lifecycle management and truncation rules, and recommends .puppet-master/workspace/<project>/<run>/<node>/
  containing AGENTS.md, parent_summary.md, attempt_journal.md, and attempt/run artifacts.
gui_related: false
gui_classification_reason: This unit covers project-facing storage behavior, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: sidecar_workspace_storage
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: sidecar_workspace_storage
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0036
preserved_exact_tokens:
- Workspace & Storage (User-Project Facing Product Behavior)
- sidecar workspace
- prevents polluting user repos
- lifecycle management
- truncation rules
- .puppet-master/workspace/<project>/<run>/<node>/
- AGENTS.md
- parent_summary.md
- attempt_journal.md
- attempt/run artifacts
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-027 - Context Injection GUI

```yaml
plan_unit_id: ARC-027
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: >-
  Context Injection defaults and any currently admitted controls use the one Settings resolver at
  their declared levels, preserving Parent Summary, Scoped AGENTS.md beyond top-level and Attempt
  Journal default policy without restoring retired controls. Keep AGENTS.md paths/byte counts,
  summary/journal inclusion and truncation records internally for enforcement/debugging. Chat
  context surfaces show capacity, cost, effective model information and useful compaction/transition
  status. Source composition, Curated/Raw source inspection, raw source payloads and per-run
  inclusion receipts remain internal for enforcement/debugging and are not user-facing. Each
  instruction/rules target still has exactly one mode, PM Controlled or Manual Override, with the
  existing saved-source refresh rules.
gui_related: true
gui_classification_reason: >-
  Defines retained instruction control modes and the visible-status/internal-accounting boundary.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
  - "Covered source spans remain losslessly available for exact-text audit."
  - "The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge."
  - "Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their own contracts."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
  - "Injection defaults/restrictions remain owner-governed; no retired control is reintroduced."
  - "AGENTS.md and summary/journal inclusion/byte counts and truncation reasons remain internal; the GUI retains basic capacity/cost/model and useful compaction status without source inspection or per-run inclusion receipts."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: context_injection_gui
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: context_injection_gui
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0037
- "DL-475; settings batch 2 round r2 complete context-inspection sweep, 2026-11-12"
preserved_exact_tokens:
- GUI Requirements (Product)
- Context Injection
- per project
- override per run optional
- Parent Summary — default ON
- Scoped AGENTS.md (beyond top-level) — default ON
- Attempt Journal — default ON
- Injected Context
- paths + byte counts
- truncation occurred (and why)
- PM Controlled
- Manual Override
negative_constraints:
  - "Do not restore user-facing context source inspection or per-run inclusion receipts through a legacy title, preserved token, shared projection or saved view state."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Each instruction/rules target has exactly one control mode and PM Controlled targets regenerate only from saved canonical
  instruction source.
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-028 - AGENTS.md Authoring Lint

```yaml
plan_unit_id: ARC-028
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: AGENTS.md Light Enforcement requires authoring-time lint when users edit AGENTS.md in Puppet Master, warning
  or erroring on directory trees, long command encyclopedias, architecture tours, redundant discoverable info, and enforcing
  budgets such as max bytes, max lines, and max headings.
gui_related: false
gui_classification_reason: This unit covers lint policy and content budgets, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: agents_md_authoring_lint
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: agents_md_authoring_lint
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0038
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0039
preserved_exact_tokens:
- AGENTS.md Light Enforcement (Product)
- Authoring-time lint
- directory trees
- long command encyclopedias
- architecture tours
- redundant discoverable info
- max bytes
- 6–10KB
- max lines
- '80'
- max headings
- '6'
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-029 - Runtime Instruction Budget

```yaml
plan_unit_id: ARC-029
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: >-
  Runtime budget enforcement computes total instruction bytes and estimated tokens before a run, warns on threshold
  exceedance, can block runs in strict mode until reduced, never truncates Work Bundle acceptance criteria, truncates
  examples/illustrative sections first, and uses deterministic truncation policy. Callers resolve max_bytes,
  warn_threshold_bytes (1..=max_bytes, defaulting to max_bytes when no lower warn point is configured), and strict_mode
  (boolean, defaulting to false / warn-only per dec-2026-02-26-context-injection-defaults) from the active
  Settings/runtime budget policy and pass them on AgentRulesContextRequest to get_agent_rules_context. The pipeline
  reads only those request values (never an unpinned settings lookup): bytes above warn_threshold_bytes within
  max_bytes emit budget_threshold_exceeded; bytes above max_bytes trigger deterministic truncation (recording truncated
  per ARC-030), after which a post-truncation block still above max_bytes emits budget_threshold_exceeded (usable) when
  strict_mode is false and refuses dispatch with budget_exceeded_strict (formatted_block_ref null, byte_count 0) when
  strict_mode is true.
gui_related: false
gui_classification_reason: This unit covers runtime budget calculation and non-GUI truncation policy.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Before a run, the pipeline computes total instruction bytes and estimated tokens. For an otherwise valid assembly whose bytes exceed the request's warn_threshold_bytes and stay within max_bytes, it returns a usable block with budget_threshold_exceeded."
- "When deterministic truncation leaves the block above request max_bytes and strict_mode is true, the pipeline returns budget_exceeded_strict with formatted_block_ref null and byte_count zero. The caller refuses dispatch."
- "Truncation never cuts Work Bundle acceptance criteria, and it truncates examples or illustrative sections first under a deterministic truncation policy."
- "For an otherwise valid assembly, if deterministic truncation leaves the block above max_bytes with strict_mode false, the result remains usable and includes budget_threshold_exceeded. When truncation removed content, the result also records truncated."
- "When settings and the resolved request values differ at assembly time, the pipeline makes the budget decision using max_bytes, warn_threshold_bytes and strict_mode from the request."
- "If the caller's active budget policy provides no lower warning threshold and no strict-mode choice, it passes warn_threshold_bytes equal to max_bytes and strict_mode false."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: runtime_instruction_budget
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: runtime_instruction_budget
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0040
preserved_exact_tokens:
- Runtime budget enforcement
- compute total instruction bytes + estimated tokens
- warn on threshold exceed
- strict mode enabled
- block run until reduced
- deterministic truncation policy
- never truncate Work Bundle acceptance criteria
- truncate “examples/illustrative” sections first
negative_constraints:
- Work Bundle acceptance criteria must never be truncated.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-030 - Truncation Recording

```yaml
plan_unit_id: ARC-030
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: Runtime budget enforcement records truncation in run metadata and UI whenever deterministic truncation occurs.
gui_related: true
gui_classification_reason: This unit covers user-visible truncation reporting in run metadata and UI.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "Whenever a deterministic truncation occurs, the run metadata records that truncation for the run."
- "The same truncation is surfaced in the UI, so the operator sees that the run's instructions were cut."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: truncation_recording
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: truncation_recording
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0040
preserved_exact_tokens:
- record truncation in run metadata and UI
- truncation
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Truncation reporting must be visible to the user.
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-031 - Context Assembly Acceptance

```yaml
plan_unit_id: ARC-031
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: Acceptance criteria require scoped AGENTS.md inclusion/exclusion according to the scoped toggle, attempt N+1
  to include only the most recent same-lineage attempt_journal when enabled, Parent Summary toggle and 10-line cap behavior,
  and promotion to require replacement/condense when AGENTS.md budget would be exceeded.
gui_related: false
gui_classification_reason: This unit covers testable runtime acceptance, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
- "The scoped toggle decides whether the scoped AGENTS.md is included or excluded for the run."
- "With the attempt journal enabled, attempt N+1 includes only the most recent same-lineage attempt_journal."
- "The Parent Summary toggle governs its injection and the summary obeys the 10-line cap."
- "Promotion requires replacement or condense when the AGENTS.md budget would otherwise be exceeded."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: context_assembly_acceptance
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: context_assembly_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0041
preserved_exact_tokens:
- Acceptance Criteria (Testable)
- scoped AGENTS enabled
- scoped AGENTS disabled
- attempt N+1
- most recent attempt_journal
- same node lineage
- Parent summary injection
- 10 lines
- Promotion never grows AGENTS.md beyond budget
- replacement/condense
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-032 - GUI Acceptance

```yaml
plan_unit_id: ARC-032
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: >-
  Acceptance preserves existing admitted resolver defaults and restrictions and requires truthful
  visible capacity/cost/model and useful compaction/truncation status. Injected Context source
  identities, inclusion/byte counts and truncation detail remain internal for enforcement/debugging;
  no context source view or per-run inclusion receipt is required.
gui_related: true
gui_classification_reason: >-
  Defines truthful visible context status without source-inspection receipts.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
  - "Covered source spans remain losslessly available for exact-text audit."
  - "The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving bridge."
  - "Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their own contracts."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created."
  - "Existing admitted Settings defaults and restrictions remain effective; retired source/presentation controls are not restored."
  - "Capacity/cost/model and useful compaction/truncation status remain visible, while source composition, prompt/source inspection and per-run inclusion receipts are absent."
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: gui_acceptance
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: gui_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0041
- "DL-475; settings batch 2 round r2 complete context-inspection sweep, 2026-11-12"
preserved_exact_tokens:
- GUI exposes the three toggles
- correct defaults
- displays injected context breakdown including truncation
negative_constraints:
  - "Do not restore user-facing context source inspection or per-run inclusion receipts through a legacy title, preserved token, shared projection or saved view state."
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-033 - Lint Acceptance

```yaml
plan_unit_id: ARC-033
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: Acceptance criteria require AGENTS.md lint to flag wiki-content patterns and budget violations, with strict
  mode able to block runs.
gui_related: false
gui_classification_reason: This unit covers lint acceptance and strict-mode blocking, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: lint_acceptance
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: lint_acceptance
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0041
preserved_exact_tokens:
- AGENTS.md lint
- wiki-content patterns
- budget violations
- strict mode can block runs
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes: []
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-034 - Route-Aware Context

```yaml
plan_unit_id: ARC-034
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: Route Context and Attention Destination Rules preserve resume_url as the precedent for precise recovery routes,
  generalize internal payload routes to Orchestrator, Chat, Source Control, GitHub, Usage, or Settings, keep concern-specific
  future record/action docs out of instruction-rule sources, and require historical /current run switching not to change project-level
  layout identity.
gui_related: true
gui_classification_reason: This unit covers user-visible attention destinations, Chat/Source Control/GitHub/Usage/Settings
  routes, and layout identity.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: route_aware_context
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: route_aware_context
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0042
preserved_exact_tokens:
- Route Context and Attention Destination Rules
- resume_url
- deep link
- Orchestrator
- Chat
- Source Control
- GitHub
- Usage
- Settings
- controlled coarse destination enum/family
- concern-specific future record/action docs
- /action
- /current
- must not change layout identity
- project-level rather than run-level
negative_constraints:
- Historical /current run switching must not change layout identity.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- The route contract layer owns the controlled coarse destination enum/family.
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs: []
```

### ARC-035 - Owner Consumer Boundary

```yaml
plan_unit_id: ARC-035
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: The Owner / Consumer Map preserves that source-preserving standardization keeps original owner and consumer
  boundaries, Plans/agent-rules-context.md remains owner for the behavior described by its preserved sections, and cross-doc
  ownership follows ContractRefs and boundary notes already present in the source text.
gui_related: false
gui_classification_reason: This unit records standardization owner/consumer boundaries, not GUI behavior.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- Covered source spans remain losslessly available for exact-text audit.
- The covered rules-context fact is represented by a fine-grained PlanUnit instead of only the residual source-preserving
  bridge.
- Plans/agent-rules-context.md remains the owner for application/project rules context while referenced owners retain their
  own contracts.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created.
validation_surfaces:
- python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
- python3 scripts/pm-plan-index.py validate
risk_class: owner_consumer_boundary
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces:
- Plans/agent-rules-context.md
node_compile_hint:
  mode: owner_consumer_boundary
  create_worknodes: false
source_lineage:
- Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:agent-rules-context-S0043
preserved_exact_tokens:
- Owner / Consumer Map
- source-preserving standardization
- owner and consumer boundaries
- Plans/agent-rules-context.md
- ContractRefs
- boundary notes
negative_constraints: []
compatibility_only_notes: []
stale_retired_dispositions: []
owner_boundary_notes:
- Plans/agent-rules-context.md remains the owner doc for preserved rules-context behavior while cross-doc ownership follows
  ContractRefs and boundary notes.
owner_hints:
- Plans/agent-rules-context.md
preserved_contractrefs:
- 'ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md'
```
