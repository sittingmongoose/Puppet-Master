# Application- and Project-Level Agent Rules -- Plan


> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: “Puppet Master” only. No open questions; deterministic defaults per `Plans/Decision_Policy.md`.


## Plan Document Status

**This is a PLAN DOCUMENT ONLY** -- No code changes have been made. This document contains:
- Durable instruction sources: Everywhere application rules, applicable work-Computer application context, and real Project rules when bound; one app-wins instruction chain remains distinct from the ordinary Settings ladder.
- Where each is stored and how they are fed into every agent
- DRY: single rules pipeline consumed by orchestrator, interview, and Assistant

ContractRef: Primitive:DRYRules, Gate:GATE-004, Gate:GATE-009, Invariant:INV-010

## Rewrite alignment (2026-02-21)

This rules model remains authoritative, and becomes more important under the rewrite described in `Plans/rewrite-tie-in-memo.md`:

- Providers, tool policy, and the agent loop MUST all consume the same **single rules pipeline** output.
  ContractRef: Primitive:DRYRules, ContractName:Plans/Crosswalk.md
- "No API keys" is now "no API keys **except Gemini** (subscription-backed API key allowed)."
  ContractRef: ContractName:Plans/rewrite-tie-in-memo.md, Invariant:INV-002
- OpenCode-style determinism means rules injection MUST be reproducible and represented in the unified event stream (seglog ledger) where relevant.
  AutoDecision: Persist rules injection provenance by including `rules_application_sha256` and `rules_project_sha256` fields in the `run.started` payload.
  ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Contracts_V0.md#EventRecord

## Executive Summary

Rule: Every invocation uses the single rules pipeline with Everywhere and actual Computer application context, and real Project rules only when bound. In No project, `project_path=None` is normal and no application, thread or Computer identity is guessed.
ContractRef: Primitive:DRYRules, PolicyRule:Decision_Policy.md§4

1. **Application-level rules (Puppet Master)** -- e.g. "Always use Context7 MCP." Apply to **every agent, everywhere**. Stored and configured at the **application** (Puppet Master) level and injected into every agent invocation regardless of project.
2. **Project-level rules** -- e.g. "Always use DRY Method." Apply to **every agent that works on that project**. Stored at the **project** (target workspace) level and injected whenever the agent is operating in the context of that project.

Rule: Every applicable instruction source is fed through the single rules pipeline for Orchestrator, Interview and Assistant, including an app Assistant invocation. App rules win on conflict as ARC-008 states; ordinary Settings narrower-level selection does not reverse instruction precedence.
ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md#7

## Relationship to Other Plans

| Plan | Relevance |
|------|-----------|
| **Plans/orchestrator-subagent-integration.md** | Orchestrator builds iteration prompts and injects context (e.g. context injection hook, coordination context). The **rules block** (application + project) must be included when building every iteration prompt or system prompt. Use the shared rules pipeline; do not duplicate rule content in the orchestrator. |
| **Plans/interview-subagent-integration.md** | Interview builds prompts for research, validation, and phase Q&A. Application rules always injected; project rules injected when the interview is run for a specific (target) project. Use the shared rules pipeline. |
| **Plans/assistant-chat-design.md** | Assistant chat sends context to the platform CLI. When the user is working in the context of a project, application rules + project rules must be included. When no project is selected, application rules including the actual Computer context, with project_path=None. Use the shared rules pipeline. |
| **AGENTS.md** | Today the Puppet Master repo's AGENTS.md contains rules like "Always use Context7 MCP." That content can be **one source** for default application rules (e.g. on first run or when no application rules file exists). Long term, application rules are a **configurable** list so the user can add/edit without editing AGENTS.md in the app repo. Current OpenAI Codex product docs support `AGENTS.md` as a native guidance surface for Codex tasks, so PM's AGENTS-centered canonical instruction model remains aligned with Codex. |

Rules-context assembly consumes cache-friendly prompt assembly from `Plans/Prompt_Pipeline.md` and treats `Plans/Provider_Stream_Mapping_External_Reference_A2A.md` as the external V0-to-A2A event mapping reference; this document does not re-own either contract.

ContractRef: ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/interview-subagent-integration.md, ContractName:Plans/assistant-chat-design.md
<a id="two-tier-rules-model"></a>
## Rule Scope Model

The normative model is not a Phase/Task/Subtask/Iteration hierarchy and does not create runtime role policy. The durable instruction scopes are:

### Application-Level Rules (Puppet Master)
- **Scope:** every agent run under Puppet Master, regardless of whether the work is Assistant, Interview, Orchestrator, or a delegated child run
- **Purpose:** global policies that apply everywhere
- **Storage:** owner record `app.agent_rules.application_markdown` at the Everywhere home, with applicable Computer application context and source revisions; the storage owner binds exact scope-aware storage refs without a second rule writer
- **Bootstrap:** if empty, seed from the Puppet Master repo `AGENTS.md`

### Project-Level Rules
- **Scope:** every agent invocation that runs against a selected project/workspace
- **Purpose:** project-specific conventions, tooling expectations, and non-obvious constraints
- **Storage:** `<project_root>/.puppet-master/project-rules.md`

### Order and precedence
- Everywhere application rules and applicable Computer application context form the application block, included first through the one rules pipeline. Computer scope does not turn Project rules into application rules.
- Project rules are included when a project context exists.
- Application rules win over project rules on conflict.
- Node/work-package/attempt-specific context is **not** another rules layer; it belongs to the Work Bundle and Memory Bundle.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Contracts_V0.md, ContractName:AGENTS.md

## Feeding Rules Into Every Agent

### Single Rules Pipeline (DRY)

- **Concept:** One module or function that, given (optional) project path, returns a **single formatted block** of text: "Application rules" + "Project rules" (if project path is set and project rules exist). All callers use this block when building prompts or system prompts.
- **Signature (EXAMPLE only):** `get_agent_rules_context(application_config, project_path: Option<&Path>) -> String`. Returns the concatenated rules block (with optional headers like "## Application rules" and "## Project rules" for clarity inside the prompt). This example illustrates the formatted text only. The one function every caller uses is `get_agent_rules_context(request: &AgentRulesContextRequest) -> AgentRulesContextResult`, the locked function contract in FABLE Deferred Action Concrete Repair Addendum - 2026-07-08; its `formatted_block_ref` names this block, and a caller injects it only when `errors[]` is empty.
- **Callers:**
  - **Orchestrator:** When building the iteration prompt (or system prompt) for each node, call the rules pipeline with the current workspace path (request `caller = orchestrator`, the run's `run_id`, its work `computer_id`, source revisions, and resolved budget inputs `max_bytes`, `warn_threshold_bytes`, and `strict_mode`); prepend or append the returned block to the prompt (or inject via the context injection hook or a dedicated "rules injector" step).
  - **Interview:** When building any prompt that goes to an agent (research, validation, phase Q&A), call the rules pipeline with the interview's target project path (request `caller = interview`, the interview's `thread_id`, its work `computer_id`, source revisions, and resolved budget inputs `max_bytes`, `warn_threshold_bytes`, and `strict_mode`); include the block in the prompt.
  - **Assistant:** When the user has a project selected, call the rules pipeline with that project path (request `caller = assistant`, the chat `thread_id`, its work `computer_id`, source revisions, and resolved budget inputs `max_bytes`, `warn_threshold_bytes`, and `strict_mode`) and include the block in the context sent to the CLI. When no project is selected, call with `project_path: None` so application rules including the actual work-Computer context are included; conversion reassembles future context from destination scope and leaves frozen history unchanged.
- **DRY:** Rule content lives in one place per layer (application store, project file). The pipeline is the single place that assembles them; no copy-paste of "Context7" or "DRY" into multiple prompt builders.
  ContractRef: Primitive:DRYRules

ContractRef: ContractName:Plans/DRY_Rules.md, ContractName:Plans/Prompt_Pipeline.md
### Where in the Prompt

- **Injection location (deterministic):** Prepend the combined rules block to the main (user) prompt for every agent invocation.
  AutoDecision: Prepend-only; do not rely on platform-specific system-prompt flags.
  ContractRef: PolicyRule:Decision_Policy.md§2, Primitive:DRYRules

## Configuration and GUI (Planning Only)
ContractRef: ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/FileManager.md

### In-app instructions editor reconciliation

The in-app project instructions editor writes the same runtime-consumed project rules and instruction files defined by this document. Jared’s 2026-11-12 answer at 8:12 AM EST was "Keep them there": Rules for every project and Rules for this project live in Settings > Personas & Crews > Defaults > Standing instructions. The first writes the existing application-rule source and the second the actual Project rule source; neither is a saved-note Memory control. The 2026-07-08 addendum's current binding below states each editor's save path: both use the Teach sheet (`cmd.chat.teach.capture` -> `TeachCaptureRequest`/`TeachCaptureResult`, `cmd.chat.teach.confirm` -> `TeachConfirmRequest`/`TeachConfirmResult`, `cmd.chat.teach.cancel` -> `TeachCancelRequest`/`TeachCancelResult` in `Plans/assistant_memory_contracts.schema.json`), with Rules for this project saving in Project scope (`scope: project`, non-empty `project_id`, `.puppet-master/project-rules.md`) and Rules for every project saving in genuine application scope (`scope: user`, `project_id: null`, `public_safe: true`, `application_scope` `WorkflowScopeV2` with `scope_kind: application` and `scope_partition: app`, `app.agent_rules.application_markdown`). Neither editor dispatches yet from Standing instructions: the outer `ChatOwnerCommandRequestV2` / `ChatOwnerCommandResultV2` envelope requires a non-empty chat `thread_id`, so both editors stay disabled until an admitted thread-less Settings envelope exists (the binding below names the gap).

Rules:
- the editor must show the canonical path and scope for the file being edited
- when editing project rules, the canonical runtime path remains `.puppet-master/project-rules.md` unless this document is updated explicitly
- the editor must not create a shadow instruction source that the rules pipeline does not read
- save, validation, lint, and dirty-state feedback must be visible in the editor surface that owns instruction editing

- **Application rules:** Expose in GUI (e.g. Settings or Config → "Application rules" / "Puppet Master rules"): list or multi-line text. Save to the same store used by the rules pipeline (file or config). Tooltip or help: "These rules are fed to every agent run by Puppet Master (orchestrator, interview, Assistant)."
- **Project rules:** Expose when a project is selected (e.g. Project settings, or a "Project rules" tab/panel): multi-line text or list that reads/writes the project's rules file. Tooltip: "These rules are fed to every agent that works on this project."
- **Defaults:** Application rules can be seeded from Puppet Master's `AGENTS.md` on first run or when the list is empty. Project rules can start empty and be filled by the user or by the interview when it generates project docs.

## Summary Table

| Layer        | Scope              | Stored at              | Fed when                          |
|-------------|--------------------|------------------------|-----------------------------------|
| Application | Every agent, everywhere | redb settings: (`settings` namespace key `app.agent_rules.application_markdown`) | Every orchestrator, interview, Assistant invocation |
| Project     | Every agent on that project | Project file: `.puppet-master/project-rules.md` | Every invocation that has a current project (orchestrator run, interview for project, Assistant with project selected) |

## Implementation Hooks (Planning Only)

1. **Define storage:** Application rules live in redb settings (`settings` namespace key `app.agent_rules.application_markdown`) combined with the work Computer's applicable application context (ARC-004). Project rules live in `<project_root>/.puppet-master/project-rules.md`.
   ContractRef: SchemaID:Spec_Lock.json#locked_decisions.storage, ContractName:Plans/storage-plan.md
2. **Rules pipeline:** Implement the one function `get_agent_rules_context(request: &AgentRulesContextRequest) -> AgentRulesContextResult` (the locked function contract in FABLE Deferred Action Concrete Repair Addendum - 2026-07-08): it loads application rules (`app.agent_rules.application_markdown`) and the work Computer's applicable application context, loads project rules only when a Project is bound, enforces the request's resolved budget inputs (`max_bytes`, `warn_threshold_bytes`, `strict_mode`), refuses fail-closed on unreadable application/Computer/project sources or strict post-truncation budget breach, and returns a result whose `formatted_block_ref` names the single formatted block when `errors[]` is empty. Use this in one place so all callers depend on it (DRY). The earlier hook text "Implement `get_agent_rules_context(app_config, project_path)` ... returns a single formatted string" is source lineage for this contract, not a second signature.
3. **Orchestrator:** When building iteration (or system) prompt, call the rules pipeline with a request for the run (`caller = orchestrator`, `run_id`, `computer_id`, the run's workspace Project when bound, source revisions, and resolved `max_bytes`, `warn_threshold_bytes`, `strict_mode`); inject the block `formatted_block_ref` names, or refuse the dispatch with the first error code when `errors[]` is not empty.
4. **Interview:** When building any agent prompt, call the rules pipeline with a request for the interview (`caller = interview`, `thread_id`, `computer_id`, the target Project when bound, source revisions, and resolved `max_bytes`, `warn_threshold_bytes`, `strict_mode`); inject the block `formatted_block_ref` names, or refuse the dispatch with the first error code when `errors[]` is not empty.
5. **Assistant:** When building context for the chat CLI, call the rules pipeline with a request for the chat (`caller = assistant`, `thread_id`, `computer_id`, the selected Project or none, source revisions, and resolved `max_bytes`, `warn_threshold_bytes`, `strict_mode`); inject the block `formatted_block_ref` names, or refuse the dispatch with the first error code when `errors[]` is not empty.
6. **GUI:** Add Application rules and Project rules (when project selected) to Settings/Config; persist and read via the same storage the rules pipeline uses.

## Instruction Bundle Integration (Application + Project + Scoped `AGENTS.md`)

This plan's durable rules pipeline remains the user-editable source of rules text, but every agent invocation assembles a deterministic **Instruction Bundle** instead of relying on legacy injector naming.

**Instruction Bundle order:**
1. Application rules
2. Project rules (when a project is selected)
3. Scoped `AGENTS.md` instruction chain, when enabled

Rules:
- the shared rules pipeline outputs rules content only; it does not inject attempt journals, parent summaries, or assistant-only memory
- Assistant memory, Attempt Journal, and Parent Summary are separate memory/context injectors and MUST NOT masquerade as rules text
- provider cache controls such as `copilot_cache_control` and Anthropic-like cache-marker eligibility are resolved by Prompt Pipeline/provider owners using explicit provider and model-id evidence; the rules pipeline must not infer cache behavior from rule text or model-id heuristics
- within the scoped `AGENTS.md` chain, closest scope wins and identical content is deduplicated deterministically
- Application rules outrank Project rules and all scoped `AGENTS.md` content; Project rules outrank scoped `AGENTS.md`
- prompt builders for Assistant, Interview, Orchestrator, and delegated child runs all use the same assembly order and names
- provider-native instruction loaders may be configured to read equivalent context files; for Gemini, settings can override `context.fileName` so `AGENTS.md` is included alongside or instead of the native Gemini context filename

ContractRef: ContractName:Plans/Contracts_V0.md#InstructionBundleAssembly, ContractName:Plans/assistant-memory-subsystem.md, ContractName:Plans/orchestrator-subagent-integration.md, ContractName:Plans/interview-subagent-integration.md

<a id="FeatureSpecVerbatim"></a>
## Feature Spec (Verbatim)

This feature defines deterministic, low-bloat context management for Puppet Master's node-graph runtime: run/work-package -> node -> attempt. It is a product requirement for the finished Puppet Master application, not a description of the current repo layout.

### Purpose
Define deterministic, low-bloat context management for Puppet Master's node-graph runtime: run/work-package -> node -> attempt. This is a product requirement for the finished Puppet Master application, not a description of the current repo layout.

### Goals
1. Fresh context per attempt with durable learning.
2. Deterministic bundle assembly that minimizes token waste.
3. Scoped instructions (`AGENTS.md`) that remain short and relevant.
4. Three user-configurable context injectors with defaults:
   - Parent Summary (default ON)
   - Scoped `AGENTS.md` beyond top-level (default ON)
   - Attempt Journal (default ON)
5. Controlled promotion of stable learnings into the nearest appropriate `AGENTS.md`.

### Artifact Types (SSOT Definitions)
#### A) Instruction Files (Durable)
**Name:** `AGENTS.md`
**Scope:** applies to the subtree rooted at the directory containing it.
**Lightness rule:** short invariants, constraints, and non-obvious conventions only.

#### B) Attempt Journal (Ephemeral, per node attempt)
**Name:** `attempt_journal.md` (or structured equivalent) stored in PM sidecar state for the relevant node scope.
**Purpose:** prevent repeated failed attempts.
**Injection:** only the most recent journal for the same node lineage is injected into the next attempt when enabled.

#### C) Parent Summary (Ephemeral, per handoff)
**Name:** `parent_summary.md`
**Budget:** 5–10 lines hard cap.
**Injection:** injected into attempt context when enabled.

#### D) Promotion (Controlled, optional)


Promotion moves stable, reusable learnings into the nearest appropriate `AGENTS.md` when the learning is non-obvious, stable, and scope-relevant.

### Context Assembly Semantics (Deterministic Cone)


Puppet Master constructs explicit bundles for each agent run:
1. **Instruction Bundle**
2. **Work Bundle**
3. **Memory Bundle**

#### Instruction Bundle
Always includes top-level `AGENTS.md` when present. When scoped `AGENTS.md` is enabled, include the applicable chain from root to the current scope directory, with closest-scope precedence and deterministic deduplication.

#### Work Bundle


Contains only what is needed to execute the current node/attempt: objective, acceptance criteria, inputs, allowed tools, and explicit constraints.

#### Memory Bundle
When enabled, inject the most recent node-lineage Attempt Journal and/or the bounded Parent Summary. Memory reads for Crews, reviews and helpers follow AMS-026: current Project and personal Every project notes only, with no private app-thread or other-Project exposure and no helper mutations.

### Visibility Rules
- coordinating runs/packages see coordinating objectives and summaries, not every child attempt journal by default
- node execution sees the current node objective, scoped instruction chain, and node-relevant memory only
- delegated child attempts inherit the same Instruction Bundle ordering plus child-specific Work/Memory Bundles
- verification/review attempts use the same assembly semantics; they do not reintroduce deprecated execution-hierarchy vocabulary

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/DRY_Rules.md
---
## Visibility examples (coordinating run → work package → node → attempt)
### Coordinating run sees
- Instruction: application/project rules plus the relevant scoped instruction chain
- Work: run and work-package objectives / acceptance criteria
- Memory: bounded summaries relevant to coordination, not every child attempt journal by default

### Work-package coordinator sees
- Instruction: application/project rules plus the applicable scoped instruction chain
- Work: work-package objectives / acceptance criteria
- Memory: package-level notes and summaries, not unrelated node-attempt journals

### Node execution sees
- Instruction: top-level plus the applicable scoped instruction chain
- Work: node objectives / acceptance criteria
- Memory: node-relevant memory only; coordinating summaries remain bounded

### Attempt execution sees
- Instruction: the same applicable instruction chain for the bound node scope
- Work: this attempt's exact objective + acceptance criteria
- Memory: latest attempt journal (if enabled) + parent summary (if enabled)
- Excludes: unrelated branches, long histories, and parent full reasoning by default
---
## Workspace & Storage (User-Project Facing Product Behavior)
Puppet Master should store these artifacts in a sidecar workspace by default:
- prevents polluting user repos
- allows consistent lifecycle management and truncation rules
Project sidecars retain their actual Project/run/node home. App sidecars live in the owning Server's app thread/run area, named by real Computer/thread/run identities without a Project placeholder; only admitted user-visible exports use the chat folder. Conversion reissues future sidecar context through its owner and never forwards unrelated journals or another run's private memory.
- `AGENTS.md` (managed or user-owned depending on mode)
- `parent_summary.md`
- `attempt_journal.md`
- attempt/run artifacts
---
## GUI Requirements (Product)
Context Injection behavior defaults use the one Settings resolver at admitted Everywhere/Computer/optional-Project and per-run levels; journal/summary/rules bodies remain their owners' data, not copied settings:
1) Parent Summary — default ON
2) Scoped AGENTS.md (beyond top-level) — default ON
3) Attempt Journal — default ON
Keep the “Injected Context” record internally for enforcement and debugging:
- AGENTS.md identity, paths and byte counts
- parent summary and attempt journal inclusion and byte counts
- truncation occurrence, reason and order
The GUI keeps basic capacity/cost/model facts and useful compaction/truncation status, with no source-composition view, prompt preview or per-run inclusion receipt (DL-475). Existing admitted Settings controls remain owner-governed; retired presentation controls are not restored.

Each instruction/rules target has exactly one control mode: `PM Controlled` or `Manual Override`. A `PM Controlled` target is regenerated only from the saved canonical instruction source. A target can switch from `Manual Override` back to `PM Controlled` only after the canonical instruction source is saved and the target is refreshed from that source.
---
## AGENTS.md Light Enforcement (Product)
### Authoring-time lint
When user edits AGENTS.md in Puppet Master:
- warn/error on:
- directory trees
- long command encyclopedias
- architecture tours
- redundant discoverable info
- enforce budgets (defaults may be decided in Plans/auto_decisions.jsonl per Plans/Decision_Policy.md):
- max bytes (e.g. 6–10KB)
- max lines (e.g. 80)
- max headings (e.g. 6)
### Runtime budget enforcement
Before a run:
- compute total instruction bytes + estimated tokens
- warn on threshold exceed
- if strict mode enabled: block run until reduced
- deterministic truncation policy:
- never truncate Work Bundle acceptance criteria
- truncate “examples/illustrative” sections first
- record truncation in run metadata and UI
---
## Acceptance Criteria (Testable)
1) With scoped AGENTS enabled, an attempt run includes top-level + applicable scope chain, and excludes unrelated scopes.
2) With scoped AGENTS disabled, only top-level AGENTS is included.
3) With attempt journal enabled, attempt N+1 includes the most recent attempt_journal from attempt N in the same node lineage, and never includes older journals by default.
4) Parent summary injection can be toggled off; when on it is capped at 10 lines and included in attempt context.
5) Promotion never grows AGENTS.md beyond budget; if budget would be exceeded, promotion requires replacement/condense.
6) The existing Settings resolver preserves admitted injection defaults and restrictions; the GUI keeps basic capacity/cost/model and useful compaction/truncation status. Source identities, inclusion/byte counts and truncation detail remain internal; no source view or per-run inclusion receipt appears.
7) AGENTS.md lint flags wiki-content patterns and budget violations; strict mode can block runs.

---

*Document created for planning only; no code changes.*

---
## Route Context and Attention Destination Rules

The existing `resume_url` pattern is the precedent for precise recovery routes: wizard and thread flows preserve a stored deep link, and the same internal payload model must generalize beyond wizards so project-level attention objects can route to Orchestrator, Chat, Source Control, GitHub, Usage, or Settings. Agent rules context records the instruction-bundle consequences of those routes; the route contract layer owns the controlled coarse destination enum/family.

Concern-specific future record/action docs are not instruction-rule sources yet. `Plans/Orchestrator_Page.md` and `/Orchestrator_Page.md` remain `/action` consumers for concern and attention workflows, while this doc only carries the context needed for scoped instructions, route-aware recovery, and project-level handoff.

Historical `/current` run switching must not change layout identity. Layout scope remains project-level rather than run-level, so route context may focus a historical or current run without rewriting the instruction/rules target identity.

## Owner / Consumer Map

This source-preserving standardization keeps the owner and consumer boundaries stated in the original document body. During this batch, `Plans/agent-rules-context.md` remains the owner doc for the behavior described by its preserved sections, while cross-doc ownership follows the ContractRefs and boundary notes already present in the original text.

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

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


## Migration Coverage

Original hash: `7815be0dff378aa826fab1ec2295a7c1e1f87c5580142922ed5b3c64a58698de`.

Run-scoped proof artifacts:
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/original_hashes.json`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/coverage_map.jsonl`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/anchor_aliases.json`

Phase 2B batches 113 and 114 atomized source spans `agent-rules-context-S0001` through `agent-rules-context-S0043` into fine-grained PlanUnits `ARC-002` through `ARC-035`, except for structural and migration-lineage dispositions. `agent-rules-context-S0044` is the PlanUnits heading, `agent-rules-context-S0045` is the retired `ARC-001` bridge disposition, and `agent-rules-context-S0046` is Migration Coverage metadata. `ARC-001` is retired to migration-lineage compatibility only and no longer uses `source_preserving_planunit` compile mode. These batches did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and they did not create WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks.

## Ledger Compile Addendum - pldg-20260627-001-feature-intake

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260627-001-feature-intake` into Agent Rules Context owner canon. It does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### ARC-036 - Application-Level Default DRY Guard

```yaml
plan_unit_id: ARC-036
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: >-
  PM applies the DRY Method as an application-level default guard through the shared rules pipeline and Instruction
  Bundle. The setting key is `app.agent_rules.dry_method_default_guard`, stored as enabled or disabled_by_user, with
  enabled as the default. Disabling it turns off only the default DRY guard and DRY-specific caveat/block behavior;
  explicit user/project instructions, safety, secrets, source authority, governance phase boundaries, permissions,
  and source-control hygiene remain active.
gui_related: false
gui_classification_reason: Defines application rules behavior and default guard semantics rather than visual presentation.
depends_on: []
unblocks: [PP-057, DR-036, DP-063, CV-299, F3-406, ATS-018]
acceptance_criteria:
  - DRY Method is default-on unless the user explicitly disables the default guard.
  - The disable path cannot bypass non-DRY authority boundaries.
  - The rule is injected through the shared Instruction Bundle route, not copied into local prompt builders.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - DRY Method rules-context fixtures
risk_class: dry_method_default_guard_drift
reasoning_tier: high
context_scope: dry_method_agent_rules_context
implementation_surfaces:
  - Plans/agent-rules-context.md
  - future application rules pipeline
node_compile_hint:
  mode: dry_method_application_default_guard
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/state/dry_method_compile_readiness_matrix.json:dry-app-default
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/state/dry_method_defaults_matrix.json:dry-default-001
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/state/dry_method_defaults_matrix.json:dry-default-004
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/records/design_atoms.jsonl:atom-0054
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/records/design_atoms.jsonl:atom-0073
  - Plans/ledgers/v2/pldg-20260627-001-feature-intake/records/design_atoms.jsonl:atom-0083
source_atom_ids: [atom-0054, atom-0073, atom-0083]
decision_refs: [dec-0016]
preserved_exact_tokens:
  - "DRY Method"
  - "default"
  - "the user can turn it off"
  - "app.agent_rules.dry_method_default_guard"
  - "enabled"
  - "disabled_by_user"
  - "Instruction Bundle"
negative_constraints:
  - Do not make DRY opt-in by default.
  - Do not make DRY impossible to disable.
  - Do not treat disabled DRY as permission to bypass explicit instructions, safety, secrets, source authority, governance, permissions, or source-control hygiene.
  - Do not create shadow instruction sources.
owner_hints:
  - Plans/agent-rules-context.md
  - Plans/Prompt_Pipeline.md
  - Plans/DRY_Rules.md
```

## FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

This addendum repairs non-runtime agent-rules rows without creating WorkNodes, implementation files, runtime artifacts, or PNC-019 evidence.

- Repairs `sfk-4008c76510d28b5c52ceedae`: `AgentRulesContextRequest` fields are `request_id`, `project_id?`, `application_rules_ref`, `project_rules_ref?`, `scoped_agents_enabled`, `max_bytes`, and `created_at_utc`. `AgentRulesContextResult` fields are `request_id`, `included_paths[]`, `formatted_block_ref`, `warnings[]`, `errors[]`, `byte_count`, and `schema_version`.
  - Locked function contract (2026-11-25, extended 2026-11-28; the `-> String` signature in ARC-009 stays as an illustration of the formatted text only): the pipeline is `get_agent_rules_context(request: &AgentRulesContextRequest) -> AgentRulesContextResult`. It never panics and never returns a bare string; every outcome is a result. Each `warnings[]` and `errors[]` entry is `{code, source_path?, detail}` where `code` is closed. Warning codes: `project_rules_missing` (a project is set and `.puppet-master/project-rules.md` does not exist; Project rules are omitted), `scoped_agents_skipped` (a scoped `AGENTS.md` was outside the cone or disabled by `scoped_agents_enabled`), `budget_threshold_exceeded` (assembled bytes exceed `request.warn_threshold_bytes` while `<= request.max_bytes`, OR after ARC-029 deterministic truncation the block still exceeds `request.warn_threshold_bytes` while `<= request.max_bytes`, OR after truncation it still exceeds `request.max_bytes` with `request.strict_mode == false`), `truncated` (deterministic truncation per ARC-029 removed illustrative/example sections because raw assembled bytes exceeded `request.max_bytes`; ARC-030 records it). Error codes: `invalid_request` (a typed-request rule below is broken: for example missing/empty `request_id`, `computer_id` or `application_rules_ref`, invalid `caller`, neither `thread_id` nor `run_id`, `project_id` and `project_rules_ref` not present together, missing required `source_revisions[]` entry for `app.agent_rules.application_markdown`, the work Computer's application context, or `.puppet-master/project-rules.md` when a Project is bound, `max_bytes` not an integer `>= 1`, `warn_threshold_bytes` not an integer in `1..=max_bytes`, `strict_mode` not a boolean, or invalid `created_at_utc`), `source_revision_stale` (any source's current revision or presence/absence differs from the entry pinned in `source_revisions[]`; the caller re-resolves the revisions and starts again), `application_rules_unreadable` (the redb settings store or `app.agent_rules.application_markdown` record cannot be opened, read, or decoded as valid UTF-8—including malformed or wrong-type settings payloads or an unreadable/non-UTF-8 pinned bootstrap `AGENTS.md` source—OR the work Computer's applicable application context for `request.computer_id` cannot be resolved, read, or decoded as valid UTF-8), `project_rules_unreadable` (`.puppet-master/project-rules.md`, or an in-cone scoped `AGENTS.md` when `scoped_agents_enabled` is `true`, exists—or its existence cannot be determined because of a filesystem/permission I/O error—and cannot be read or is not valid UTF-8), `budget_exceeded_strict` (`request.strict_mode` is `true` and after ARC-029 deterministic truncation the block is still over `request.max_bytes`). Budget decision from request inputs (`max_bytes`, `warn_threshold_bytes`, `strict_mode`): raw bytes `<= warn_threshold_bytes` yield no budget warning or error; `warn_threshold_bytes < raw_bytes <= max_bytes` emits `budget_threshold_exceeded` (usable); `raw_bytes > max_bytes` runs ARC-029 deterministic truncation (emitting `truncated` when content is removed), after which post-truncation bytes `<= warn_threshold_bytes` are usable with `truncated`, `warn_threshold_bytes < final_bytes <= max_bytes` are usable with `truncated` and `budget_threshold_exceeded`, `final_bytes > max_bytes` with `strict_mode == false` are usable with `budget_threshold_exceeded` (plus `truncated` if trimmed), and `final_bytes > max_bytes` with `strict_mode == true` emit `budget_exceeded_strict` and refuse dispatch. Partial-output decision: the result is usable if and only if `errors[]` is empty. With warnings only, `formatted_block_ref` names the assembled block and the caller prepends it (ARC-010). With any error, `formatted_block_ref` is null, `byte_count` is 0, and the caller must not start the agent run: Orchestrator, Interview and Assistant refuse that dispatch with the first error code as the reason. No caller may fall back to a partial block, for example Everywhere application rules alone when the work Computer's application context is unreadable, or application rules alone when project rules exist but are unreadable. The pipeline does not retry. A read error is evaluated again only when the caller starts again or the user retries; `invalid_request` and `budget_exceeded_strict` stay failed until their input changes.
  - Typed request (2026-11-26, extended 2026-11-28; carries ARC-009's scope-aware input and ARC-029's resolved budget policy, so the field list in the bullet above is extended, not replaced). `AgentRulesContextRequest`: `request_id` string (UUID); `caller` closed enum `orchestrator | interview | assistant`; `computer_id` string (required: the actual work Computer whose applicable application context is read, ARC-004; it is never a Project identity); `thread_id?` string and `run_id?` string (the application/thread identity: Interview and Assistant carry `thread_id`; Orchestrator carries `run_id`, plus the `thread_id` of the thread that started the run when there is one; at least one of the two is present); `project_id?` string and `project_rules_ref?` string (present together exactly when a Project is bound; both absent is `project_path=None`, which omits Project rules only); `application_rules_ref` string; `source_revisions[]` array of `{source_ref, revision}` objects, both non-empty strings, with one entry for each source the caller resolved: the application-rules record `app.agent_rules.application_markdown` (always: current record revision/SHA-256 of UTF-8 bytes, or the literal string `absent` when unseeded; if unseeded and the caller pins a bootstrap `AGENTS.md` source in `source_revisions[]`, the pipeline reads that pinned revision and fails with `application_rules_unreadable` or `source_revision_stale` on read/decode/revision failure, whereas a matching `absent` record with no bootstrap entry leaves the Everywhere layer empty), the work Computer's applicable application context for `computer_id` (always: current revision/SHA-256 when applicable context exists, or the literal string `absent` when that Computer has none; matching `absent` is valid with no warning, appearing/disappearing/changed context is `source_revision_stale`, and unreadable/undecodable/unreachable Computer context is `application_rules_unreadable`), `.puppet-master/project-rules.md` (always when a Project is bound: its revision is the SHA-256 of the file bytes when the file exists, and the literal string `absent` when it does not), and any in-cone scoped `AGENTS.md` files resolved when a Project is bound and `scoped_agents_enabled` is `true` (SHA-256 of file bytes); `scoped_agents_enabled` boolean; `max_bytes` integer, at least 1; `warn_threshold_bytes` integer, `1 <= warn_threshold_bytes <= max_bytes` (resolved by the caller from the active Settings/runtime budget policy for this scope/run; defaults to `max_bytes` when no lower warn point is configured); `strict_mode` boolean (resolved by the caller from the active Settings/runtime budget policy for this scope/run; defaults to `false`, warn-only per `Plans/auto_decisions.jsonl` `dec-2026-02-26-context-injection-defaults`; `true` blocks on post-truncation `max_bytes` breach per ARC-029); `created_at_utc` string (RFC 3339 UTC). The pipeline reads exactly the named revisions and uses only the request's resolved `max_bytes`, `warn_threshold_bytes`, and `strict_mode`; it never substitutes a newer revision or performs an unpinned policy lookup. A project-rules entry of `absent` that still matches (no file) gives the `project_rules_missing` warning and a usable block without Project rules; a file that now exists where the entry says `absent`, or a file now missing where the entry names a hash, is `source_revision_stale`; app sidecar paths it reports are named by the request's real `computer_id`, `thread_id` and `run_id`, never a Project placeholder. `AgentRulesContextResult` keeps the fields listed above.
- Repairs `sfk-d708c289ede618386ed6a0fd`: GUI placement is `Settings > Rules & Commands > Instructions`. Commands are `cmd.rules.validate`, `cmd.rules.save_application`, `cmd.rules.save_project`, and `cmd.rules.revert`. Dirty states are `clean`, `dirty`, `validating`, `saving`, `saved`, and `save_failed`.
  - Current binding (2026-11-25, updated 2026-11-28, supersedes the placement and command spellings in the bullet above; DL-475 follow-up "Keep them there", 2026-11-12): the panel path is `Settings > Personas & Crews > Defaults > Standing instructions`, holding the two editors Rules for every project (`app.agent_rules.application_markdown` at the Everywhere home) and Rules for this project (`.puppet-master/project-rules.md`), per ARC-011. `Settings > Rules & Commands > Instructions` and the four `cmd.rules.*` spellings are retired: they are not registered in `Plans/UI_Command_Catalog.md` and nothing dispatches them. The registered commands (each with concrete Draft 2020-12 request/result definitions in `Plans/assistant_memory_contracts.schema.json` matching `Plans/Commands_System.md` central command contract records, and all remaining `handler_unavailable` until native handler admission) are: new rule = `cmd.chat.teach.capture` with `mode: new` and `origin_surface: teach_document` (`Plans/assistant_memory_contracts.schema.json#/$defs/TeachCaptureRequest` -> `TeachCaptureResult`, `persisted: false`); edit an existing rule = `cmd.chat.teach.capture` with `mode: correct` and `origin_surface: teach_document` naming `target_rule_source` and/or `target_memory_id` and `expected_revision` (UI_Command_Catalog `teach_document` row "Edit a written rule", `TeachCaptureRequest` -> `TeachCaptureResult`); save = `cmd.chat.teach.confirm` (`Plans/assistant_memory_contracts.schema.json#/$defs/TeachConfirmRequest` -> `TeachConfirmResult`, ACD-477), which performs validation (secret/privacy screening and revision check) inside the save so there is no separate validate command; revert/discard = `cmd.chat.teach.cancel` (`Plans/assistant_memory_contracts.schema.json#/$defs/TeachCancelRequest` -> `TeachCancelResult`, `persisted: false`, `status: cancelled | refused`). Scope binding across both editors: Rules for this project uses Project scope (`scope_kind: project` on capture/cancel; `scope: project`, non-empty immutable `project_id`, `target_rule_source: .puppet-master/project-rules.md`, and `application_scope` forbidden on `TeachConfirmRequest`) to write `.puppet-master/project-rules.md`; Rules for every project uses genuine application scope (`scope_kind: application`, `project_id: null`, and required `application_scope` `WorkflowScopeV2` with `scope_kind: application`, `scope_partition: app`, `project_id: null`, `project_home_server_id: null`, `named_plan_id: null`, and non-empty `server_id` on capture/cancel; `scope: user`, `project_id: null`, `public_safe: true`, that same required `application_scope`, and `target_rule_source: app.agent_rules.application_markdown` on `TeachConfirmRequest`) to reach durable Save at `app.agent_rules.application_markdown` without ever borrowing a focused, empty, or sentinel Project id. All three are bound to the scope-aware `ChatOwnerCommandRequestV2` -> `ChatOwnerCommandResultV2` envelope (`Plans/UI_Command_Catalog.md`, `Plans/projects_refresh_command_bindings.json`), passing the owner payload via `owner_input_schema_ref` / `owner_input_ref` / `owner_input_sha256`; on the owner schemas (`TeachCaptureRequest`, `TeachConfirmRequest`, `TeachCancelRequest`), `thread_id` is required non-empty from chat surfaces (`slash`, `natural_language`, `message_menu`, `wand`) or legacy `scope: thread`, and accepts `null` for a `teach_document` payload without an active chat thread (never fabricating a synthetic thread id). That `null` is accepted at the owner layer only: both outer envelopes require a non-empty `thread_id` (`Plans/application_workflow_contracts.schema.json#/$defs/ChatOwnerCommandRequestV2` and `#/$defs/ChatOwnerCommandResultV2`), Standing instructions never borrows a focused, recent or synthetic chat thread to fill it, and no admitted envelope yet identifies a thread-less Settings invocation. So from `Settings > Personas & Crews > Defaults > Standing instructions` New, Edit, Save and Discard are shown disabled and nothing dispatches them, before or after native handler admission, until an admitted thread-less Settings envelope exists; that missing envelope is the open gap. Turn a rule off is `cmd.chat.teach.revoke` (catalog `teach_document` row), which is not registered: it is a handlerless candidate excluded as `candidate_not_registered` in `Plans/Wiring_Matrix.production.exclusions.json`, so Turn off is shown disabled with `command_not_registered` and nothing dispatches it until that command is admitted. Save/dirty states the Teach sheet opened from Standing instructions shows once that envelope is admitted (until then the editor stays `clean` with Save disabled): `clean` (no draft, or draft equals the saved text; Save disabled) -> `dirty` on any edit; `dirty` -> `clean` on `cmd.chat.teach.cancel` (draft discarded, nothing written) or when the draft is edited back to the saved text; `dirty` -> `validating` on Save; `validating` -> `saving` when screening and the revision check pass, or -> `save_failed` when either refuses; `saving` -> `saved` when the confirm result is durable, or -> `save_failed` on any write error; `saved` shows the existing `Rule saved · View` receipt, closes the sheet and returns the editor to `clean`; `save_failed` keeps the sheet open with the draft intact and the owner's refusal reason inline, and Save again re-enters `validating` (no automatic retry). The File Editor has no instructions mode; `Plans/FinalGUISpec.md` §18 routes the in-app instructions editor here.

## Working Notebook Integration Addendum (2026-09-05)

Packet `PM-WNC-2026-09-05-v1`. The Attempt Journal (ARC-019) and Parent Summary (ARC-020) keep their exact current contracts: the Attempt Journal stays an ephemeral per-node-attempt sidecar artifact whose most recent same-lineage journal is the only one injected into the next attempt, and the Parent Summary keeps its 5-10 line hard cap and independent handoff scope. Worker notebooks (scope `worker_lineage`, owned by `Plans/Working_Notebook.md` WN-012) extend accessible working detail without creating a second independently maintained retry summary: the latest journal and the bounded Parent Summary MAY carry bounded references to deeper notebook entries (entry_id + revision), and the next attempt resolves them through the notebook read tool within normal tool and admission limits when policy allows — never as full-history injection, never by replacing or editing the journal/summary artifacts from notebook code paths. Node retry therefore reuses relevant lineage learning without inheriting unrelated histories, and unrelated branches or long histories remain excluded by default.

```yaml
plan_unit_id: ARC-037
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: Attempt Journal and Parent Summary contracts are unchanged; worker notebooks integrate by bounded reference, not duplication. The latest same-lineage Attempt Journal and the capped Parent Summary remain the retry-facing injectors, may carry bounded notebook entry references resolved on demand through notebook tools within normal limits, and notebook code paths never edit or duplicate the journal or summary artifacts. No second independently maintained retry summary exists, and full notebook history is never injected into worker prompts.
gui_related: false
gui_classification_reason: Injection integration is prompt-context behavior, not GUI work.
depends_on: [ARC-019, ARC-020, WN-012]
unblocks: []
acceptance_criteria:
  - Attempt N+1 still receives only the most recent same-lineage journal and the capped summary.
  - Deeper notebook detail is reachable by reference without full-history injection.
  - Notebook paths never write journal/summary artifacts.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: duplicate_summary_truth
reasoning_tier: standard
context_scope: rules_and_context
implementation_surfaces: [Plans/agent-rules-context.md, Plans/Working_Notebook.md, Plans/orchestrator-subagent-integration.md]
node_compile_hint: {mode: context_contract_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_packet:PM-WNC-2026-09-05-v1:WNC-N14
  - source_packet:PM-WNC-2026-09-05-v1:WNC-A43
preserved_exact_tokens: ["attempt_journal.md", "parent_summary.md", "5-10 line", "by reference"]
negative_constraints:
  - Do not duplicate the Attempt Journal or Parent Summary in notebook storage.
  - Do not inject full notebook history into worker prompts.
owner_hints: [Plans/agent-rules-context.md, Plans/Working_Notebook.md]
```

ContractRef: ContractName:Plans/agent-rules-context.md, ContractName:Plans/Working_Notebook.md, ContractName:Plans/orchestrator-subagent-integration.md

## Build practices addendum (DL-2615, 2026-12-02)

DL-2615 makes the build practices defaults for what Puppet Master builds in a user's project. This addendum adds the stronger-guard check to promotion of learnings from repeated failures. It creates no WorkNodes, NodeSeeds or build tasks.

### ARC-038 - Promotion tries a stronger guard before a prose rule

```yaml
plan_unit_id: ARC-038
unit_type: requirement
status: accepted
owner_doc: Plans/agent-rules-context.md
canonical_text: >-
  For a promotion candidate from the Attempt Journal (ARC-019), first try the stronger guards in EP-3104's order.
  Retain the guard proof from EP-3104 and the reason any stronger guard could not hold the mistake. Promote the
  learning to a durable AGENTS.md rule only when none of those stronger guards can hold it and it meets ARC-021's
  existing promotion criteria. Use the nearest appropriate instruction file under ARC-018. When a working guard
  replaces an existing prose rule, delete that line. The AGENTS.md light-enforcement and instruction budgets still
  apply under ARC-028, ARC-029 and ARC-031. This is the promotion route PWIZ-127 records.
gui_related: false
gui_classification_reason: The requirement governs Attempt Journal promotion and instruction-file changes.
depends_on: ["DL-2615", "ARC-018", "ARC-019", "ARC-021", "ARC-028", "ARC-029", "ARC-031", "EP-3104", "PWIZ-127"]
unblocks: []
acceptance_criteria:
  - "Feed a repeat failure into Attempt Journal promotion with a viable stronger guard and a superseded instruction line. The recorded guard fails on the real earlier mistake, passes on a legal neighbour, and the diff removes the line without adding a duplicate rule."
  - "Feed a stable, scoped candidate none of the stronger guards can hold. Inspect the promotion result for the reason and the nearest appropriate AGENTS.md line, subject to the same light-enforcement budget."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: promotion_contract
reasoning_tier: standard
context_scope: agent_rules_context_standardization
implementation_surfaces: ["Plans/agent-rules-context.md"]
node_compile_hint: {mode: promotion_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md#DL-2615"
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A10"
  - "pm-mail 1202203048 (pm7-build, 2026-12-02): owner split"
preserved_exact_tokens:
  - "Attempt Journal"
  - "AGENTS.md"
  - "light-enforcement"
negative_constraints:
  - "Do not promote to prose when a stronger guard can hold the fix."
  - "Do not increase the existing instruction-file or instruction-bundle budget."
owner_hints: ["Plans/agent-rules-context.md", "Plans/Executor_Protocol.md"]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/agent-rules-context.md#ARC-018, ContractName:Plans/agent-rules-context.md#ARC-019, ContractName:Plans/agent-rules-context.md#ARC-021, ContractName:Plans/agent-rules-context.md#ARC-028, ContractName:Plans/agent-rules-context.md#ARC-029, ContractName:Plans/agent-rules-context.md#ARC-031, ContractName:Plans/Executor_Protocol.md#EP-3104, ContractName:Plans/Planning_Wizard.md#PWIZ-127
