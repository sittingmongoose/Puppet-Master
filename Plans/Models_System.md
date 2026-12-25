# Models System (Canonical SSOT)


## Canonical owner-section requirements

These requirements are canonical live specification text for this owner document and preserve the required product, runtime, storage, UI, and governance details in owner-section form.

### Coverage blocker provider/model precedence owner section
> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: "Puppet Master" only. No open questions; deterministic defaults per `Plans/Decision_Policy.md`.

## 0. Scope and SSOT status

This document is the **single canonical source of truth** for the Puppet Master model selection, configuration, and variant system — how models are identified, selected through the shared Defaults list or run choices, and cycled via presets. All other plan documents MUST reference this document by anchor (e.g., `Plans/Models_System.md#MODEL-ID`) rather than restating model selection rules or variant definitions.

Models_System also owns live provider/model capability snapshot fields used by chat, prompt assembly, runtime routing, and settings surfaces, including context-window and max-token limits, fallback-chain eligibility, capability provenance, and requested/effective model disclosure. Legacy `platform_specs` / `platform_specs.rs` references from the removed Rust/Iced implementation are source-lineage only; they are not an active provider/model capability SSOT and must not be called as `platform_specs::context_window(provider)` or `platform_specs::fallback_model_ids(platform)`.

ContractRef: Primitive:DRYRules, ContractName:Plans/DRY_Rules.md

### SSOT references (DRY)
- Locked decisions: `Plans/Spec_Lock.json`
- Canonical contracts (events/tools/auth): `Plans/Contracts_V0.md`
- DRY + ContractRef rule: `Plans/DRY_Rules.md`
- Canonical terms: `Plans/Glossary.md`
- Deterministic ambiguity handling: `Plans/Decision_Policy.md` + `Plans/auto_decisions.jsonl`
- CLI-bridged providers: `Plans/CLI_Bridged_Providers.md`
- Provider OpenCode: `Plans/Provider_OpenCode.md`
- Persona system: `Plans/Personas.md`
- Run modes: `Plans/Run_Modes.md`
- OpenCode baseline (models): `Plans/OpenCode_Deep_Extraction.md` §7H
- GUI specification: `Plans/FinalGUISpec.md`

---

## Provider/model precedence and settings resolution


### Scope and owner boundaries

This section is the single owner section for provider/model precedence across run, seam, package, node, overseer, and delegated-subagent scope.

- Parallel-node worktree assignment may narrow the allowed provider/model surface for a node, but it does not replace the requested-versus-effective resolver record.
- Ownership transitions between overseer and delegated-subagent levels must stay in this owner section so later addenda elaborate the policy without replacing the canonical resolver contract.

### Three-axis settings model

Settings resolution is always described on three axes:
- `source`: where a candidate value came from (`manual_override`, `surface_default`, `scope_policy`, `account_default`, `config_default`; retired `persona_preference` and `provider_default` are historical read vocabulary).
- `request`: the value explicitly requested for this run or child run.
- `execution`: the value actually handed to the selected provider/runtime after capability checks, worktree assignment, and policy gating.

The display grammar MUST preserve the distinction between requested and effective values for provider, model, variant, effort, auth mode, and account identity.

### Deterministic precedence by scope

The plain rule is: **What you pick for a run wins; then the account's own default if you sent the run to that account; then this project's list; then Everywhere.**

Technical source order (the build/page sources apply only where their owners already declare them):
1. explicit run-envelope override
2. scoped owner policy for the active execution unit (`run`, `seam`, `package`, `node`, `overseer`, or delegated subagent)
3. surface or stage default
4. default of an account the person explicitly selected for this run, if no earlier model is set
5. This project defaults list, omitted for No project
6. Everywhere, then factory configuration default

Persona and command model fields are retired compatibility inputs, never candidates. Computer, last-used and provider-default candidates no longer select a model. Parent/policy ceilings apply to every source. Historical receipts keep their source-order version and original numbers.

Rules:
- the same inputs and availability set MUST produce the same effective result
- scope-specific policy MAY narrow or pin provider/model choices, but it MUST still emit requested versus effective values
- parallel-node worktree assignment participates in precedence when a worktree owner constrains the allowed provider/model surface for that node
- ownership transitions between overseer and delegated-subagent levels MUST emit a fresh resolver record instead of silently inheriting stale effective state

### Resolver inputs and emit shape

Resolver inputs MUST include:
- requested Persona and run-envelope overrides
- surface/stage defaults
- scope owner policy (`run`, `seam`, `package`, `node`, `overseer`, delegated-subagent)
- capability snapshot and model metadata
- account/profile availability
- worktree assignment and execution-role context
- permission ceiling and mutation policy

The resolver MUST emit one shared record containing at least:
- `requested_platform`, `effective_platform`
- `requested_model`, `effective_model`
- `requested_variant`, `effective_variant`
- `requested_auth_mode`, `effective_auth_mode`
- `requested_account_id?`, `effective_account_id?`
- `execution_role`
- `selection_reason`
- `resolver_matrix_entry`
- `worker_policy_display`
- `skipped_persona_controls[]`

That emit shape is consumed by runtime snapshots, inspectors, and owner transitions; later sections in this document elaborate, but do not replace, this owner section.

Provider/model concern surfaces share the concern lifecycle vocabulary used by runtime owners: `active`, `acknowledged`, `resolved`, and `dismissed` remain separate states; `resolution_kind` includes `accepted_risk`; and any concern-action confirmation matrix must disclose whether model/provider selection may proceed, block, retry, or require user confirmation. `Plans/GUI_Rebuild_Requirements_Checklist.md` consumes those first-class concern lifecycle and lineage requirements without becoming the provider/model owner.

Dispatch context and worktree precedence are part of this owner section. `DispatchContext.provider_id`, `model_id`, and provider/model precedence must cover run, seam, package, node, overseer, delegated-subagent, parallel-node worktree assignment, and ownership transitions. `Plans/Executor_Protocol.md`, `Plans/WorktreeGitImprovement.md`, `Plans/orchestrator-subagent-integration.md`, and `Plans/Crosswalk.md` consume this policy, including `/persona/surface/default` compatibility wording, but do not replace it.

Node execution settings use requested-vs-effective disclosure across `/model/effort/persona`, `/model/effort`, `/settings`, `/type`, runtime-model policy, node-worker policy, and per-node execution. `feature seam`, `work package`, node, work-package overseers, and overseer-spawned subagents may each carry provider/model/effort defaults and overrideability; auto-selected defaults may use `/easiest` policy only when it is explicit in the resolver record. package-based worktrees require `/ordering` and lane rules for dependent-node execution, and safe-point-like state handoff must remain tied to the canonical safe-point contract.

Run Graph consumers must map worker and /verifier identity back to the requested/effective snapshot. `Plans/Run_Graph_View.md` / `/Run_Graph_View.md` may display `Provider / Model`, `worker_provider`, `worker_model`, `verifier_provider`, and `verifier_model`, but those are compatibility labels over the canonical `/effective` provider/model record.

GitHub and project account context are separate selection inputs: `GitHub_Integration`, `GitHub_Integration.md`, `storage-plan`, and `storage-plan.md` consume current-repo, current-account, selected_repo_id, and project-scoped account policy state without moving the provider/model precedence owner out of this document.

Adjacent owner references repeatedly implicated in provider/model cleanup include `Plans/FinalGUISpec.md`, `Plans/storage-plan.md`, `Plans/Multi-Account.md`, `Plans/Widget_System.md`, `Plans/Prompt_Pipeline.md`, `Plans/Executor_Protocol.md`, `Plans/Orchestrator_Page.md`, `Plans/Provider_OpenCode.md`, `Plans/UI_Command_Catalog.md`, `Plans/Permissions_System.md`, `Plans/CLI_Bridged_Providers.md`, `Plans/assistant-chat-design.md`, `Plans/Project_Output_Artifacts.md`, `Plans/Provider_Stream_Mapping_External_Reference_A2A.md`, `Plans/Tools.md`, `Plans/Glossary.md`, and `Plans/Personas.md`; they are consumers or adjacent owners, not substitutes for this provider/model precedence section.

Runtime/storage identity fields must keep `Plans/Contracts_V0.md`, `Plans/Orchestrator_Page.md`, `/Contracts_V0.md`, and `/Orchestrator_Page.md` aligned: `requested_persona` and `effective_persona` are canonical, `_id` variants are compatibility labels, and `/runtime/storage` account fallback fields must not disappear from requested/effective disclosure.

Owner-of-owners cleanup is implementation-relevant: 00-plans-index.md, plans-index, Decision_Log, Decision_Log.md, rewrite-tie-in-memo, rewrite-tie-in-memo.md, feature-list, feature-list.md, newfeatures.md, addendum-to-plan-map, SSOT rows, highest-value owner-of-owners routing, promoted-feature phasing, `/packages/lanes/overseers`, `/tab`, tier-era execution, `/effective` identity, and rewrite-critical contracts must not amplify drift for provider/model selection.

Run Graph event-update vocabulary is historical input only. `Plans/Run_Graph_View.md` / `/Run_Graph_View.md` event-update rows such as `TierChanged`, `IterationStart`, `GateStart`, `GateComplete`, `UserInteractionRequired`, and `EvidenceStored` must be mapped to current execution-unit and requested/effective model events before they drive provider/model UI.

Provider account snapshots are runtime-wide. `storage-plan` and `storage-plan.md` must model durable provider account snapshots for runs and for other actor classes that use the same provider runtime, not only the run actor class.

Resolver selection reason text is concise but structured. Standard explanation snippets include `Package overseer default`, `Seam integration default`, `Node implementation match: Rust + backend`, `Review pass default`, `Recovery actor default`, and `Provider fallback from requested model`.

Requested/effective runtime identity uses the `requested_*` and `effective_*` field families as canonical cross-system IDs. `Contracts_V0`, `Contracts_V0.md`, `_id` compatibility fields, and `/runtime` consumers may expose those IDs, but they must not collapse requested, effective, account, provider, model, execution role, or operational identity into one value.

Provider IDs and model IDs remain explicit in effective snapshots: `anthropic/` namespace prefixes, `provider_id: cursor`, `provider_id`, `model_id`, and `/effective` values are retained as data, not rewritten into display-only names.

Pre-run chain configuration keeps isolation explicit. `Plans/chain-wizard-flexibility.md` / `/chain-wizard-flexibility.md` consumers may expose `pre-run` setup, but `/isolation` remains part of the model/runtime selection record when it affects provider or execution behavior.

Storage-backed model selections are canonical-record entries. `Plans/storage-plan.md` / `/storage-plan.md` must preserve the durable selection record rather than treating model choice as transient UI text.

Model selection surfaces expose `Workers`, `Providers & Models`, `Execution Identity`, and `HITL` as first-class labels. `/model`, multi-account context, orchestrator-only recovery, `Recovery`, and `Governance` states may drive those surfaces, but the labels must stay tied to the shared model owner contract.

Node and package settings must preserve `node-effective` and `overseer-effective` snapshots when graph-patch-triggered work changes provider behavior. `/package/node`, provider-model, overseer-controlled, `/model`, `/config`, `/review`, and delegated-subagent records all resolve through the same requested/effective model contract.

Execution object copies are execution-object-level records, not loose GUI hints. The GUI must not-forget node-worker and `/model` ownership when it renders or copies provider/model state for execution objects.

Legacy tier-scoped references from `Plans/feature-list.md`, `Plans/00-plans-index.md`, `/feature-list.md`, `/00-plans-index.md`, and feature-list material are compatibility inputs only and cannot override the current provider/model owner contract.

Resolution receipts may preserve exact explanatory labels such as `Requested model: claude/sonnet`, `Effective model: claude/sonnet`, `Reasoning effort: requested high -> skipped`, `/sonnet`, `Inherited from Project policy`, `Overridden by Package override`, and `Reason: provider does not support effort on this model`; those labels describe the /source of a requested/effective decision rather than becoming a separate resolver schema.

Provider integration references across `Plans/Provider_OpenCode.md`, `Plans/Permissions_System.md`, `Plans/CLI_Bridged_Providers.md`, `/Provider_OpenCode.md`, `/Permissions_System.md`, and `/CLI_Bridged_Providers.md` remain adjacent implementation surfaces for model/provider execution.

Cross-system account rows marked already-canonical must keep `Models_System`, `Models_System.md`, `/account`, and cross-system provider/account behavior aligned with this owner contract.

Adjacent UI and persona compatibility references preserve both full paths and legacy aliases for `Plans/FinalGUISpec.md`, `Plans/storage-plan.md`, `Plans/Orchestrator_Page.md`, `Plans/Personas.md`, `/FinalGUISpec.md`, `/storage-plan.md`, `/Orchestrator_Page.md`, and `/Personas.md`.

Blocked model/runtime state records preserve `blocked_reason_code = waiting_approval` without losing `tier_id`, `tier_type`, `request_id`, `blocked_sequence`, `waiting_approval`, `human-in-the-loop`, `blocked_reason_code`, `human-in-the-loop.md`, or blocked-episode context.

Selection and execution receipts keep three trace axes distinct: execution/result axis, source axis, and request axis. For example, `/result`, `/attempt`, `/runtime`, and `/skipped/clamped` values describe the receipt location and skip/clamp outcome rather than redefining model identity.

Multi-account and persona compatibility references preserve `Plans/Multi-Account.md`, `Plans/Orchestrator_Page.md`, `Plans/Personas.md`, `/Multi-Account.md`, `/Orchestrator_Page.md`, and `/Personas.md` when provider/account context is displayed beside model selection.

Runtime artifact panels may expose `Runtime_Artifacts_Panel`, `Runtime_Artifacts_Panel.md`, `Show in Usage`, and `Show in Ledger`, but those labels are views over the provider/model snapshot and receipt state.

Help and explanation copy must preserve copy-depth and concept-governance metadata. `Personas.md`, `Models_System`, `Models_System.md`, `FinalGUISpec.md`, `/help`, authored-copy, `Expert`, and `ELI5` outputs may simplify presentation, but they must not simplify the underlying provider/model contract.

Executor integration requires execution-scoped provider/model context. `Plans/Executor_Protocol.md`, `/Executor_Protocol.md`, `/runtime`, `/executor`, and execution-unit identity are the minimum anchors for dispatch, retry, blocked handling, and receipts.

Cost and receipt views must remain canonical. `/Ledger`, deep-link targets, `cost_usage`, and artifact-local UI state must resolve to shared Usage/Ledger identity instead of creating artifact-local cost or receipt models.

Repository-wide catalog references may cite `Plans/*.md`, top-level plan coverage, and the current `61` plan-file inventory, but those references do not move provider/model ownership out of this document.

Execution settings preserve distinct execution-settings defaults and overrides for run/global context, feature seams, work packages, nodes, work-package overseers, feature-seam overseers, and overseer-delegated node workers. `/model`, `/global`, and `/override` values all remain visible as requested/effective provider/model state.

Node worker policy is dynamic-by-default from node scope and `/type`. node-worker, `/package/node`, per-node, and `/model/effort` settings are configuration inputs, not ad hoc per-node manual model names.

Delegation policy remains explicit. delegation-policy settings decide whether overseers may use subagents for node work and, if allowed, which provider/model policy governs delegated node workers.

Lifecycle transitions require an event model: the event that causes each state transition must be represented with the execution-unit, provider/model snapshot, blocked-state, and receipt identity that made the transition valid.

The legacy four-tier hierarchy from newfeatures.md and the canonical chain-wizard-flexibility / chain-wizard-flexibility.md node-graph model are incompatible execution models; compatibility text must name four-tier and node-graph explicitly instead of blending them.

Simple help must simplify explanation, not rename the model: canonical names stay stable, ELI5 mode explains them more plainly, and friendly labels cannot create parallel object names that drift away from contracts.

Interview routing keys must reject duplicated phase words: interview-phase-phase and interview-phase-phase-* are routing-key bugs, not alternate model identifiers.

Route-target records must make resume_url concrete. A route-target may point back to a resume_url, but the resolver still records the target owner and route reason.

Tab identity is scoped. `tab_id` must not be reused for side-panel subviews, browser tab IDs, workspace tab IDs, widget slots, or compare-target variants.

Runtime-control support receipts use explicit support chips or rows: `Temperature: 0.2 -> Honored`, `Top-p: 1.0 -> Clamped to 0.9`, and `Reasoning effort: High -> Skipped` are display labels over the requested/effective model capability check.

Artifact-opening surfaces consume the same subject-open resolver. Runtime_Artifacts_Panel, Runtime_Artifacts_Panel.md, subject-open, artifact-bearing, and artifact-opening state do not create bespoke provider/model opening rules.

Model selection can be lane-aware when lane policy requires it. lane-level, security-focused, lane-aware, package-level, and `/graph` constraints must be represented in the model binding if a lane enforces a provider/model.

Worktree visibility records may expose `/worktree/branch/tier` and `/lane`, but package/lane ownership, contamination, restore eligibility, and promotion posture must not stop at legacy tier status.

Scope labels must distinguish Everywhere, Computer, optional Project, application work, surface, role, seam, package, node, manual, turn, session, run, task, and subagent sources. `/session/run/task/subagent` and `/package/node` are explicit override scopes.

Provider/model settings are never single-project by assumption: runtime-affecting overrides may be app, project, `/per-package`, seam, `/package/seam/node`, overseer, or delegated-subagent scoped, and the resolver must preserve the scope that selected or constrained the value.

The owner-doc cleanup rule is strict: if anchor tables, `/body` prose, addenda, or compatibility examples leave old and new provider/model models both canonical in the same surface, this document must collapse the split-brain rule into one requested/effective resolver statement instead of treating audit value-add wording as product canon.

Concern and `/corroboration` state for provider/model selection is operational, not surface-level decoration. Execution-core owners must record whether concern evidence changes selection, blocks execution, permits accepted risk, or only annotates the requested/effective receipt.

Routing, `/registry/governance`, and provider/model ownership contradictions stay with this owner-doc until resolved; adjacent docs may consume registry or routing outcomes, but they cannot define a second provider/model authority.

Planning and `/output` surfaces consume the same subject-open model as artifact-opening flows. file-opening documentation may realize a chosen subject, but it must not replace the shared subject-open resolver or create provider/model-specific open rules.

Transport-vs-upstream identity remains visible: vs-upstream provider/runtime examples must disclose whether `/runtime` identity belongs to the transport wrapper or the upstream provider.

Executor compatibility keeps `Executor_Protocol`, `Executor_Protocol.md`, `/seam`, `/execution`, execution-unit, and TierContext references mapped to the current execution-unit context and package/seam overseer governance model.

GUI/help labels keep expert and canonical terms stable. GUI, `/Expert`, `/help`, `/loaded`, and `/canonical` views may simplify loaded terms, but canonical names remain the source of truth.

Tier-native ingestion and active-agent tracking are legacy compatibility inputs. tier-native, active-agent, lane-aware scheduling, and worktree tracking must resolve through package/lane ownership rather than reviving tier-native execution semantics.

## 1. Canonical model identifier
<a id="MODEL-ID"></a>

### 1.1 Format

A model is identified canonically by `provider_id/model_id`.

Rules:
- split on the first `/` only.
- `provider_id/model_id` remains the stored and runtime-canonical model identifier.
- label cleanup, grouping, family pooling, and runtime-platform grouping must never rewrite the canonical identifier.
- GUI indexing and grouping may use a normalized internal key for `/collision-safe` behavior, but user-facing dropdowns/cards still display the cosmetic label and never rewrite the stored canonical model id.
- Canonical model IDs align with persisted vocabulary in `Plans/Contracts_V0.md` (`/Contracts_V0.md` in legacy path references); contracts may cite the model provider namespace, but they do not redefine this identifier grammar.

ContractRef: ContractName:Plans/OpenCode_Deep_Extraction.md, ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Prompt_Pipeline.md

### 1.2 Runtime-platform distinction

Model identity and runtime-platform identity are separate concerns.

Required fields:
- `requested_model` / `effective_model` keep the canonical model id
- `requested_runtime_platform_id` / `effective_runtime_platform_id` disclose the concrete runtime surface
- `requested_model_provider_id` / `effective_model_provider_id` disclose the model vendor namespace when that differs from the runtime surface label
- `source_class?`, `source_confidence?`, and `source_authority?` record the usage-evidence authority for the selected runtime surface
- when model/runtime selection is shown beside usage data, legacy `provider_usage_source_kind?` maps through Usage/Contracts aliases into `source_class` / `source_authority` and preserves whether the evidence is project-local, provider/API-backed (`/API-backed`), API-key-derived, OAuth-quota-derived, or estimated instead of flattening all model rows into one source label
- legacy `provider_signal_confidence?` records confidence for provider-derived signals only until normalized into `source_confidence`; it is a migration/display alias and not a competing model-row authority field
- `model_id_raw`, `effort`, `compact_threshold`, `auth_family`, `pool_scope`, `effective_runtime`, and `effective_runtime_snapshot` remain inspectable runtime/model fields when they affect selection, compatibility, or requested/effective disclosure.
- In `/OpenCode-era` multi-platform availability, platform-mapping is additive: raw IDs and `provider_id/model_id` stay exact, while runtime-platform fields distinguish active surfaces such as `gemini_direct`, `antigravity_cli`, OpenCode bridges, and Cursor CLI without renaming the canonical model ID. The legacy `gemini_cli` surface remains retired/source-lineage vocabulary only.

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Multi-Account.md, ContractName:Plans/storage-plan.md

### 1.3 Display-name policy

GUI labels may clean spacing or casing for readability, but they must preserve meaningful tokens such as version, `mini`, `pro`, `flash`, `thinking`, and coding-plan suffixes.

Duplicate runtime availability remains runtime-qualified. If the same canonical model appears through multiple runtime surfaces, the UI disambiguates with secondary runtime-platform context instead of minting a fake new canonical model id.

GUI `/disambiguation` uses secondary text such as `/runtime/auth-family/billing` context when a `cleaned-label` collision occurs. Cosmetic display labels, normalized internal keys, and collision-safe grouping must not mutate the stored `provider_id/model_id`.

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/usage-feature.md, ContractName:Plans/Models_System.md
## 2. Model and runtime selection priority
<a id="SELECTION-PRIORITY"></a>

Model and runtime selection remains deterministic and follows the same requested/effective runtime pipeline used elsewhere.

**What you pick for a run wins; then the account's own default if you sent the run to that account; then this project's list; then Everywhere.**

| Priority | Source | Description |
|---|---|---|
| 1 | explicit override | The run's model/depth picker, selected preset, sheet row or per-request model |
| 2 | scoped owner policy | A build's rule for this piece of work; existing parent/managed ceilings always apply |
| 3 | surface or stage default | A page's existing built-in default, including the Wizard's eligible GUI preference |
| 4 | manually selected account default | Only if the person sent the run to this account and no earlier model is set |
| 5 | This project | Project's copy of the same defaults list; absent for No project |
| 6 | Everywhere/factory | App-wide list, then the declared factory default |

Behaviour change (MD1 A, MD2 NEITHER, MD3 A): remove the old Persona rung 3, Computer rung 6, permitted last-used rung 8 and provider-default rung 9. Commands no longer supply saved model requests. Keep old scoped owner rung 2 and surface/stage rung 4 as technical rungs 2 and 3; insert the manually selected account at 4, and resolve Project then Everywhere at 5 and 6. The old conservative/standard/aggressive selection policies and stored default variants no longer alter this order. This is a model-default exception to ordinary Everywhere/Computer/Project settings layering; Computer capacity and availability still constrain execution. A run with an explicit model keeps it when its account changes. Automatic account selection/rotation does not read that account's default. Historical receipts are never renumbered.

ContractRef: PolicyRule:Decision_Policy.md§3, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FinalGUISpec.md

Selection rules:
- the runtime first resolves the concrete provider entry/runtime surface, then the effective model within that surface.
- `provider_family_id` may influence pooling or fallback, but it does not replace the concrete provider entry selection.
- if the runtime internally reroutes to another effective model or model variant, that deviation is captured as runtime evidence; it does not rewrite the frozen requested selection.
- model availability and capability checks must consider the concrete runtime surface, not just the vendor model namespace.
- Retired Gemini CLI deterministic selection precedence (`--model`, `GEMINI_MODEL`, `settings.json` `model.name`, local model router, provider default, and `general.plan.modelRouting`) is retained only as source-lineage. Active CLI-runtime selection in this lane belongs to Antigravity CLI (`agy`, `agy models`, `--model`) and must record requested/effective model evidence without treating Gemini CLI as an active provider.

Fallback resolution emits a `fallback_chain[]` in the requested/effective model snapshot. Each entry carries `rank`, `provider_entry_id`, `model_id`, `candidate_source`, `eligibility_state`, `capability_delta_refs[]`, `rejection_reason?`, and `selected`. `fallback_model_ids[]` may appear only as a compatibility projection over `fallback_chain[]` for historical consumers; it is not an owner source and must not be populated from legacy `platform_specs`.

ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/usage-feature.md
## 3. Model options configuration

<a id="MODEL-OPTIONS"></a>

### 3.1 Per-provider options


Provider-specific options are configured under `config.provider.<provider_id>.options`:

```toml
[provider.anthropic.options]
max_output_tokens = 64000

[provider.openai.options]
max_output_tokens = 32000
```

## Ledger Compile Addendum - pldg-20260624-001-provider-updates

This addendum compiles accepted provider-update ledger atoms into canonical model/provider registry requirements. It does not create WorkNodes, NodeSeeds, executable queues, implementation files, generated governance artifacts, or production build tasks.

### MS-113 - Provider-Owned Model Catalog And Evidence States

```yaml
plan_unit_id: MS-113
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  The model registry is provider-owned: PM stores concrete Provider -> models rows by runtime/account/billing/transport route, then optionally groups rows by provider family for display. The same upstream model may appear under multiple providers, and each row must carry support_state, verification_state, media_input, media_output, generated_media_routes, account_profile requirements, requested/effective provider/model/effort fields, and source_lineage. Public Antigravity `agy` rows must be stored as explicit model rows for `Gemini 3.5 Flash (Medium)`, `Gemini 3.5 Flash (High)`, `Gemini 3.5 Flash (Low)`, `Gemini 3.1 Pro (Low)`, `Gemini 3.1 Pro (High)`, `Claude Sonnet 4.6 (Thinking)`, `Claude Opus 4.6 (Thinking)`, and `GPT-OSS 120B (Medium)` with text output, image input, PDF input, generated image, generated video, generated audio/TTS, music, artifact output, effort label, verification state, and source provenance fields; generated-media flags stay false unless row-specific artifact proof exists. Antigravity OAuth/internal `gemini-3.1-flash-image` is a separate capability-gated generated-image route, not a public `agy` CLI model row and not Gemini Direct. Catalog presence, OpenCode server routing, Models.dev visibility, or OpenCode Go availability is not end-to-end proof for PM-baked direct providers.
gui_related: false
gui_classification_reason: Backend provider/model registry and evidence semantics rather than visual presentation.
depends_on: [CV-094]
unblocks: [MA-062, F3-400, MGAC-094, UF-074]
acceptance_criteria:
  - Provider rows are keyed by concrete runtime/account/billing/transport route, not only vendor family.
  - Provider family grouping remains display/policy metadata and does not collapse distinct providers that offer overlapping models.
  - Every row can expose support_state, verification_state, media capability fields, account-profile requirements, requested/effective identity, and source refs.
  - Catalog presence alone cannot mark a row green or implementation-ready.
  - Public `agy` text/coding rows appear in Settings/model capability data with generated-media flags false unless exact generated-artifact proof exists.
  - Settings image-generation support rows expose OpenAI API-key `gpt-image-2`, Responses `image_generation`, mandatory OpenAI/Codex subscription-backed image generation, MiniMax `image-01`, Gemini Direct where verified, Antigravity OAuth/internal `gemini-3.1-flash-image`, and gated/disabled/unverified providers as route-specific entries rather than a Gemini-primary list.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260624-001-provider-updates
risk_class: provider_catalog_drift
reasoning_tier: high
context_scope: provider_model_registry
implementation_surfaces: [Plans/Models_System.md, Plans/Multi-Account.md, Plans/Contracts_V0.md, Plans/Media_Generation_and_Capabilities.md]
node_compile_hint: {mode: provider_owned_model_catalog, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260624-001-provider-updates:atom-0009
  - pldg-20260624-001-provider-updates:atom-0016
  - pldg-20260624-001-provider-updates:atom-0027
  - pldg-20260624-001-provider-updates:atom-0048
  - pldg-20260624-001-provider-updates:atom-0049
  - pldg-20260624-001-provider-updates:atom-0107
  - pldg-20260624-001-provider-updates:atom-0112
  - pldg-20260624-001-provider-updates:atom-0140
  - pldg-20260624-001-provider-updates:atom-0142
  - pldg-20260624-001-provider-updates:atom-0143
  - pldg-20260624-001-provider-updates:atom-0144
source_atom_ids: [atom-0009, atom-0016, atom-0027, atom-0035, atom-0046, atom-0048, atom-0049, atom-0050, atom-0051, atom-0059, atom-0060, atom-0071, atom-0074, atom-0091, atom-0092, atom-0098, atom-0100, atom-0101, atom-0102, atom-0103, atom-0104, atom-0105, atom-0107, atom-0109, atom-0112, atom-0117, atom-0118, atom-0119, atom-0125, atom-0126, atom-0127, atom-0128, atom-0129, atom-0130, atom-0131, atom-0132, atom-0135, atom-0138, atom-0140, atom-0142, atom-0143, atom-0144]
preserved_exact_tokens: ["Provider -> models", "Provider -> models, Provider -> models", "OpenCode", "Models.dev", "support_state", "verification_state", "media_input", "media_output", "generated_media_routes", "requested_model_profile", "effective_model_profile", "fallback_used", "capability_checks", "agy models", "Gemini 3.5 Flash (Medium)", "Gemini 3.5 Flash (High)", "Gemini 3.5 Flash (Low)", "Gemini 3.1 Pro (Low)", "Gemini 3.1 Pro (High)", "Claude Sonnet 4.6 (Thinking)", "Claude Opus 4.6 (Thinking)", "GPT-OSS 120B (Medium)", "text output", "image input", "PDF input", "generated image", "generated video", "generated audio/TTS", "music", "artifact output", "verification state", "source provenance", "gemini-3.1-flash-image", "gpt-image-2", "image_generation", "OpenAI/Codex subscription-backed image generation", "image-01"]
negative_constraints:
  - Do not collapse providers that offer the same model into one vendor-family account row.
  - Do not treat Models.dev catalog presence or OpenCode server routing as PM direct-provider E2E proof.
  - Do not keep Gemini CLI as an active provider row; preserve `gemini_cli` only as retired/source-lineage vocabulary.
  - Do not add public text-only `agy` rows to the image-generation engine picker as if they generate images.
  - Do not collapse Antigravity public `agy` CLI text/coding rows with the separate OAuth/internal `gemini-3.1-flash-image` generated-image route.
owner_hints: [Plans/Models_System.md, Plans/Multi-Account.md, Plans/Contracts_V0.md, Plans/FinalGUISpec.md, Plans/Media_Generation_and_Capabilities.md]
```

### MS-114 - Direct Coding-Plan Provider Route Matrix

```yaml
plan_unit_id: MS-114
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Direct coding-plan providers are first-class Provider -> models routes in PM. Kimi For Coding, MiniMax M Plan global, Z.AI/Zhipu coding-plan routes, GitHub Copilot direct hosted API, Alibaba/Qwen Coding Plan global and CN rows, and other OpenCode/Models.dev coding-plan families must be represented as separate provider entries with route-specific base URLs, credential/profile requirements, model ids, media support, support-state, and verification-state. Rows without local end-to-end prompt proof remain disabled, capability-gated, unverified, or separate-profile rather than purchase blockers. MiniMax Coding Plan is the former-name/search alias of MiniMax M Plan (DL-259).
gui_related: false
gui_classification_reason: Backend model/provider catalog and provider-route metadata rather than visual presentation.
depends_on: [MS-113]
unblocks: [MA-062, MGAC-097, UF-075]
acceptance_criteria:
  - Kimi For Coding is green only for tested text, thinking, and image-input routes and is not marked as image generation.
  - MiniMax global coding plan is green for tested text, thinking, image input, and separate `image-01` generation; MiniMax CN remains separate/unverified with a global key.
  - Z.AI/Zhipu rows preserve standard, coding-plan, Anthropic, and Zhipu base-route distinctions and mark overload, plan-not-included, balance, and resource-package states accurately.
  - GitHub Copilot direct hosted API uses `https://api.githubcopilot.com` with `/models` and `/chat/completions`, no `/v1`, and no native image-generation route.
  - Unpurchased or unverified coding-plan families do not block compile and are not marked green.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260624-001-provider-updates
risk_class: coding_plan_route_drift
reasoning_tier: high
context_scope: direct_coding_plan_providers
implementation_surfaces: [Plans/Models_System.md, Plans/Multi-Account.md, Plans/Contracts_V0.md, Plans/usage-feature.md]
node_compile_hint: {mode: direct_coding_plan_provider_matrix, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260624-001-provider-updates:atom-0107
  - pldg-20260624-001-provider-updates:atom-0126
  - pldg-20260624-001-provider-updates:atom-0127
  - pldg-20260624-001-provider-updates:atom-0128
  - pldg-20260624-001-provider-updates:atom-0129
  - pldg-20260624-001-provider-updates:atom-0140
source_atom_ids: [atom-0107, atom-0108, atom-0109, atom-0110, atom-0111, atom-0112, atom-0124, atom-0125, atom-0126, atom-0127, atom-0128, atom-0129, atom-0131, atom-0132, atom-0135, atom-0138, atom-0140]
preserved_exact_tokens: ["Kimi For Coding", "MiniMax Coding Plan", "MiniMax CN", "Z.AI", "Zhipu", "GitHub Copilot", "Alibaba Coding Plan", "Qwen", "alibaba-coding-plan", "alibaba-coding-plan-cn", "kuae-cloud-coding-plan", "minimax-coding-plan", "minimax-cn-coding-plan", "tencent-coding-plan", "umans-ai-coding-plan", "zai-coding-plan", "zhipuai-coding-plan", "https://api.githubcopilot.com", "/models", "/chat/completions", "/v1"]
negative_constraints:
  - Do not require Jared to buy additional subscription plans to finish provider planning.
  - Do not mark untested or inaccessible coding-plan rows green from catalog presence alone.
  - Do not prepend `/v1` to GitHub Copilot direct hosted routes.
  - Do not collapse global and CN/regioned provider IDs into one credential/profile row.
owner_hints: [Plans/Models_System.md, Plans/Multi-Account.md, Plans/Contracts_V0.md, Plans/usage-feature.md, Plans/FinalGUISpec.md]
```

### MS-115 - Provider-Specific Thinking Effort And Transform Defaults

```yaml
plan_unit_id: MS-115
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Thinking effort is part of the model selection intent, chosen inside the model picker, and resolves through provider/model-specific support. PM must store requested effort separately from supported variants and effective wire mapping, then disclose honored, skipped, clamped, unsupported, and partially supported outcomes. Current transforms include Claude Code print-mode thinking models, Antigravity model-specific choices, Codex/OpenAI `model_reasoning_effort`, Cursor model/route caveats, GitHub Copilot `reasoning_effort` only where the hosted model supports it, Kimi `thinking` and `reasoning_effort` with `xhigh|max -> high`, Z.AI/Zhipu preserved thinking plus GLM-5.2 `high|max`, MiniMax M3 `none|thinking`, MiniMax M2 defaults, and Alibaba/Qwen `enable_thinking` as an explicit PM-owned verification gap.
gui_related: false
gui_classification_reason: Provider/model transform and effective-wire behavior; GUI consumes the state but does not own it.
depends_on: [MS-113]
unblocks: [F3-400, ACD-424, CV-293]
acceptance_criteria:
  - Requested effort and effective provider wire value are both recorded for every provider attempt.
  - Unsupported or clamped effort requests do not silently become successful support claims.
  - OpenCode/Models.dev defaults are treated as source-lineage for PM-owned transforms, not copied adapter code.
  - Qwen/Alibaba `enable_thinking` is not assumed for coding-plan rows until PM verifies or maps it explicitly.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260624-001-provider-updates
risk_class: effort_transform_drift
reasoning_tier: high
context_scope: provider_effort_mapping
implementation_surfaces: [Plans/Models_System.md, Plans/Prompt_Pipeline.md, Plans/Contracts_V0.md, Plans/FinalGUISpec.md]
node_compile_hint: {mode: provider_specific_effort_mapping, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260624-001-provider-updates:atom-0017
  - pldg-20260624-001-provider-updates:atom-0052
  - pldg-20260624-001-provider-updates:atom-0113
  - pldg-20260624-001-provider-updates:atom-0114
  - pldg-20260624-001-provider-updates:atom-0139
source_atom_ids: [atom-0017, atom-0018, atom-0052, atom-0069, atom-0086, atom-0088, atom-0089, atom-0090, atom-0106, atom-0113, atom-0114, atom-0126, atom-0127, atom-0128, atom-0129, atom-0131, atom-0139, atom-0140]
preserved_exact_tokens: ["thinking effort", "reasoning_effort", "model_reasoning_effort", "thinking", "reasoningEffort", "xhigh|max -> high", "high", "max", "none", "thinking", "enable_thinking", "clear_thinking", "reasoning_content", "temperature", "topP", "topK", "toolStreaming=false"]
negative_constraints:
  - Do not expose generic low/medium/high effort variants for provider/model rows where current evidence excludes them.
  - Do not clear Z.AI/Zhipu thinking content when preserved-thinking semantics are required.
  - Do not assume Alibaba coding-plan rows receive `enable_thinking` just because OpenCode applies it to `alibaba-cn`.
owner_hints: [Plans/Models_System.md, Plans/Contracts_V0.md, Plans/Provider_Stream_Mapping_External_Reference_A2A.md, Plans/FinalGUISpec.md]
```

### 3.2 Per-model options

Model-specific options override provider defaults:

```toml
[provider.anthropic.models."claude-sonnet-4"]
max_output_tokens = 128000
temperature = 0.7
```

### 3.3 Standard option fields

#### 3.3.1 Runtime and pricing capability fields

The capability matrix includes transport-shaping and billing-shaping fields that are consumed by provider adapters, prompt assembly, and usage attribution.

ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Contracts_V0.md

| Field | Type | Meaning |
|---|---|---|
| `system_role_name` | string | Role name used for system-level instructions (`system` or `developer`) |
| `streaming` | bool | Provider supports incremental stream delivery |
| `tool_use` | bool | Provider/runtime surface supports tool calls |
| `context_window_tokens` | integer | Provider/model advertised total context window for the concrete runtime surface |
| `max_input_tokens` | integer? | Maximum input budget when the provider distinguishes input from total context |
| `max_output_tokens` | integer? | Maximum output/generation budget for the concrete provider/model entry |
| `effective_context_window_tokens` | integer | Runtime-safe context limit after route, account, model variant, and policy clamps |
| `fallback_chain[]` | array | Ordered fallback candidates with rank, provider/model identity, eligibility, capability deltas, rejection reason, and selected marker |
| `thinking_blocks` | bool | Provider can emit or replay reasoning/thinking blocks |
| `cache_control` | enum/string | Cache strategy family supported by the provider surface |
| `cache_with_oauth` | bool | Cache markers remain valid when this surface is authenticated with OAuth |
| `assistant_prefill` | bool | Assistant-prefill semantics are supported |
| `parallel_tool_calls` | bool | Provider supports true parallel tool-call issuance |
| `image_input` | bool | Image payloads accepted |
| `max_payload_bytes` | integer | Hard payload ceiling |
| `pricing_version` | string | Versioned pricing metadata key used for cost calculation |
| `billing_entity_mode` | enum | whether billing attribution is account-only or requires billing-entity keying |
| `billing_entity` | string? | Billable quota or tenant dimension used in `(model_id, provider_id, billing_entity)` cost keys when applicable |
| `billing_source` | string? | Display/evidence label for the pricing source, including free-tier, server-authoritative, user override, or estimate-only paths |

ContractRef: ContractName:Plans/usage-feature.md, ContractName:Plans/Prompt_Pipeline.md

Capability checks are data-driven and must not devolve into scattered `if-else` branches. Gemini Direct and Antigravity CLI keep distinct active capability entries; retired Gemini CLI capability tokens remain compatibility/source-lineage only. Gemini `disableCache` compatibility evidence maps through `cache_control` / `cache_with_oauth` rather than a hidden provider flag.

Provider/catalog discovery remains dynamic and model-scoped. OpenCode `models.dev` and provider `/catalog` evidence may supply model-level capability metadata such as reasoning, `/tool/temperature` support, limits, modalities, and pricing; PM records this as capability data rather than hardcoding provider defaults. Selectable-unit snapshots preserve `requested_default` and `effective_capabilities` so UI defaults and runtime routing can explain which provider/model entry was requested and what capability block was actually discovered. `cursor-agent models` is live catalog evidence whose returned IDs may encode reasoning variants directly, so PM must discover those IDs instead of inferring variants from vendor name alone.

Capability snapshot provenance is mandatory for context-window, max-token, and fallback fields. Each snapshot records `capability_snapshot_id`, `provider_entry_id`, `model_id`, `runtime_surface_id`, `source_refs[]`, `source_kind`, `observed_at_utc`, `verification_state`, and `staleness_state`. Unknown, opaque, stale, inferred, clamped, and unsupported states must remain visible rather than silently substituting a legacy default.

#### 3.3.2 `system_role_name` values

Role-mapping is data-driven through `system_role_name`. OpenAI reasoning surfaces use developer-role semantics by setting `system_role_name = "developer"`, and bridged-provider adapters must stay aligned with `Plans/CLI_Bridged_Providers.md` rather than inventing local role names.

| Provider family | `system_role_name` |
|---|---|
| Anthropic | `system` |
| OpenAI standard | `system` |
| OpenAI reasoning family | `developer` |
| Gemini Direct | `system` |
| Antigravity CLI | `system` |
| Gemini CLI (retired/source-lineage only) | `system` |
| Other providers | `system` by default |

ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Executor_Protocol.md

#### 3.3.3 Compaction threshold defaults

Per-model defaults are part of the model metadata and MAY be overridden by model-specific config:
- `pressure_start_pct = 70`
- `pressure_aggressive_pct = 85`
- `large_block_threshold = 1200`
- per-model `compact-threshold` override when defined; unknown capability state must be shown explicitly rather than guessed.

ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FinalGUISpec.md

### 3.4 Provider transform layer

Per-provider normalization and options injection is handled by the provider transform layer (`Plans/CLI_Bridged_Providers.md`). This includes:
- Message normalization (e.g., Anthropic rejects empty content).
- Provider-specific headers and features (e.g., Anthropic beta headers).
- Schema transformation for tool definitions.
- Max output token enforcement.

Provider-side context caching, cache-key / cache-TTL support, and large-context / 1M beta handling are model/runtime capability facts, not PM web-content-cache behavior. When a provider SDK exposes `setCacheKey` or an equivalent cache-key hook, PM records the provider-side cache semantics in provider capability and request metadata so reuse, billing, and debugging remain tied to the effective runtime surface.

Provider cache-config remains internal `/automatic` behavior for MVP: PM may surface raw/debug evidence for reuse, billing, and troubleshooting, but it does not expose provider-cache controls as a general user-facing settings surface.

Provider cache marker names are provider/runtime-specific and must stay explicit in capability evidence. Anthropic and `/OpenRouter` surfaces may expose `cacheControl`, Bedrock may expose `cachePoint`, OpenAI-compatible surfaces may expose `cache_control`, and Copilot-style surfaces may expose provider-native variants such as `copilot_cache_control`; PM maps those names into the canonical `cache_control` capability/billing vocabulary without pretending the upstream wire fields are identical.

Compatibility evidence that labels a Google Vertex AI/Google AI cache-marker gap as `cachePoint` is treated as a `cache_control`/`cachedContent` capability issue; PM must emit the native cache marker for the selected route or repeated 5-15K-token prompt spans may be BILLED again instead of reusing cache.

Anthropic/Bedrock cache support must preserve message/cache marker placement and provider metadata support such as `metadata.user_id` where available; OpenCode issue evidence `#11083`, `#11276`, and `#8138` remains reference evidence for deployments where that support affects cache behavior.

Provider-specific request shaping remains capability evidence rather than generic runtime logic. OpenCode-discovered Alibaba entries such as `alibaba-cn` may require `enable_thinking=true` for reasoning models, so PM records `enable_thinking` as provider-specific request metadata for that runtime surface instead of treating it as a universal model option.

Google Vertex Anthropic 1M-context support is runtime-path-specific. PM must not hardcode one universal 1M-context signal because implementation-reference issues disagree on whether the correct signal is a header or a body field depending on endpoint and /runtime path (`#14003`, `#17494`, `#14055`). The capability snapshot must keep the endpoint/runtime-path evidence, effective context window, and any required model-id suffix, shadow variant, or model-id rewrite rules explicit.

Reasoning/effort controls must be resolved per runtime surface across direct providers, bridged CLIs, and subagents because OpenCode evidence shows provider-specific behavior across OpenAI, Copilot, Anthropic, Bedrock, Gemini, Groq, Azure, OpenRouter, Venice, Alibaba-compatible, and ZAI-compatible surfaces.

OpenAI/Azure-family API-family selection and API path selection are per-model and `/per-provider` model/runtime compatibility facts. Azure loaders that switch between `responses()` and `chat()` based on `useCompletionUrls` must preserve that choice in provider capability and request metadata; non-OpenAI Azure-hosted models must not be forced down the wrong OpenAI API path because upstream hangs have been observed when `useCompletionUrls` selects an incompatible route (`#12949`, `#17552`).

OpenCode reference evidence prefers the Responses API for OpenAI, while Chat-Completions-only proxies have known compatibility issues (`#15016`, `#7793`); PM records the selected OpenAI/Azure API family per model/runtime instead of assuming a universal route.

ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Provider_OpenCode.md

---

<a id="MODEL-ERRORS"></a>

## 4. Model availability and error handling

### 4.1 Availability and runtime-surface checks

A model is available only when its provider/runtime surface is registered, authenticated, reachable, and compatible with the requested run posture.

Model catalog entries carry `model_lifecycle_state` with closed values `active | deprecated | sunset_pending | sunset | removed`. Deprecated models may continue for compatible existing work with a `deprecation_notice_ref?`; `/sunset` or `sunset` models require `sunset_at_utc?` and `replacement_model_id?` when known and are not eligible for new dispatch unless an explicit compatibility policy permits them. Removed models, like `sunset` models, are not eligible for new dispatch unless an explicit compatibility policy permits them (CV-144); apart from such a policy-authorized dispatch, removed models are retained only for history, receipts, and migration lineage. The MS-135 model lifecycle table states the same rule (2026-11-26).

Provider stop reasons and finish-reason normalization rules are not sufficient tool-loop completion evidence. Gemini and OpenAI-compatible providers can emit tool calls while also reporting `finish_reason = stop`; PM's `/control-flow` logic must continue through tool execution, tool-result ingestion, and response continuation checks instead of treating `finish_reason` or `finish_reason = stop` as final by itself (`#14972`).

ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Run_Modes.md

<a id="MODEL-OVERFLOW-DETECTION"></a>
<a id="OVERFLOW-DETECTION"></a>

### 4.1A Overflow detection owner anchor

Model overflow detection is a model/runtime capability question before it becomes a retry or compaction decision. The model capability snapshot owns `context_window`, `effective_context_window`, `max_input_tokens`, `max_output_tokens`, `supports_truncation_signal`, and provider-specific overflow signal evidence. An adapter or provider may report overflow, length truncation, context-window exhaustion, or equivalent status, but it must preserve the provider signal and requested/effective model snapshot instead of converting it into a generic retry reason. Prompt compaction and context assembly consume these fields through `Plans/Prompt_Pipeline.md#COMPACTION` and `#COMPACTION-THRESHOLDS`; runtime retry policy consumes the classified outcome after model overflow has been attributed.

ContractRef: ContractName:Plans/Prompt_Pipeline.md#COMPACTION, ContractName:Plans/CLI_Bridged_Providers.md#ERROR-CLASSIFICATION

### 4.2 Pricing metadata and stale-pricing behavior

Pricing metadata is versioned. `pricing_version` identifies the pricing table used for cost calculation. User-supplied overrides are applied before warnings. Doctor integration warns when stored pricing metadata is stale relative to the current provider metadata snapshot.

ContractRef: ContractName:Plans/usage-feature.md, ContractName:Plans/FinalGUISpec.md

Cost attribution is keyed by `(model_id, provider_id, billing_entity)` when the provider's quota semantics depend on a billing entity; persisted records may expose a stable `billing_entity_id` or alias, but `billing_entity` is the canonical dimension for model pricing. Free-tier rows show `$0` with a `billing_source` label so cost displays do not flatten provider/runtime billing provenance.

AWS Bedrock pricing uses the same `pricing_version`, stale-pricing warning, and user-override path as other providers; AWS-specific region-prefix or price-drift evidence is handled by the Bedrock lookup below rather than hardcoded price branches.

OpenCode product pricing is a reference formula, not an authoritative PM cost source. PM may cite `packages/opencode/src/session/index.ts:getUsage` and `/opencode/src/session/index.ts:getUsage` when explaining the baseline estimate: normalize `/input` and `/output/reasoning/cache` buckets, then apply `input_rate`, `output_rate`, `cache_read_rate`, and `cache_write_rate` to `cache_read`, `cache_write`, and output/reasoning token buckets, using `over-200k` tiers when pricing metadata provides them. Provider-sensitive cache heuristics and provider caveats such as OpenRouter cache/input reporting differences remain visible in raw/debug cost evidence.

The explanatory formula is per 1M token pricing units: `input * input_rate`, `output * output_rate`, `cache_read * cache_read_rate`, `cache_write * cache_write_rate`, and `reasoning * output_rate`; the estimate may still be inaccurate for some providers such as OpenRouter because of cache/input reporting differences.

A pre-start run estimate reads these rates only through the pricing snapshot it names in `basis.pricing_snapshot_id`; the estimate contract, its labelling and its no-basis rule are owned by `Plans/usage-feature.md` UF-104, and an estimate is never a UsageRecord.

Provider-sensitive token counting uses `token_counting_adapter_id`, `token_counting_basis`, and `counting_semantics` before cost or budget enforcement reads canonical UF-085 token buckets. Provider raw counts may be preserved for audit, but the adapter result is what feeds `input_total`, `input_non_cached`, `cache_read`, `cache_write`, `cache_write_1h` / `cache_write_ttl` where exposed, `output_total`, `output_visible`, `reasoning` / `thoughts`, `provider_total`, and `context_estimate`. Legacy `input_tokens`, `output_tokens`, `cache_read_input_tokens`, `cache_creation_input_tokens`, and `reasoning_tokens` remain compatibility import/export aliases only.

Thread context details retain basic capacity/effective-window, token/cost and effective model information plus useful compaction status. Role/tool/source composition and grouped source breakdowns remain internal for enforcement/debugging, with no Curated/Raw source inspection or per-run inclusion receipt (DL-475).

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/usage-feature.md

### 4.3 Bedrock region prefix lookup

Region-prefix mapping MUST use an explicit lookup table rather than string slicing.

For Bedrock, region and `/model-id` rewrite rules are deterministic provider-runtime compatibility facts: PM may add the required regional prefix only through the table below and must honor no-rewrite exemptions for ARNs and provider-native ids that are already canonical.

| Region family | Prefix |
|---|---|
| `us-east-*`, `us-west-*` | `us` |
| `eu-*` | `eu` |
| `ap-*` | `ap` |
| `sa-*` | `sa` |
| unknown/new region | no implicit prefix; require explicit mapping update |

ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Architecture_Invariants.md

### 4.4 Two Gemini providers


### 4.5 Web tool provider capability alignment

This consumer-capability section mirrors the linked owner contract and stays aligned with it.

Core rules:
- The provider capability matrix must preserve capability tier separately from routing posture: Firecrawl, Tavily, and Exa retain real webfetch capability and must not be flattened to fallback-only merely because Site Reader is preferred.
- Site Reader is the DEFAULT and PRIMARY webfetch routing path; Firecrawl, Tavily, Exa, and other provider routes remain fallback/alternative paths that require explicit configuration, Site Reader failure, or an operation-specific override.
- Anthropic and OpenAI websearch support must remain labeled native (model) / model-native, not pm-composed.
- The two-class provider model, model-native vs backend/API, is a DESIGN PRINCIPLE for provider settings and routing disclosure, not just a display classification.
- DuckDuckGo capability rows must preserve native-ish search, PM-composed research/fetch/extract, and partial crawl behavior instead of flattening those cells to unsupported.
- Google must remain a pluggable adapter slot with display label Google, and its ledger support semantics must not be collapsed away.
- The Firecrawl configuration field set must preserve proxy_mode with the exact supported enum values and the self-hosted Fire Engine limitation note.
- The Firecrawl owner section must preserve the base configuration fields and default-disabled state already restored in the live owner doc.
- Firecrawl provider identity canon includes exact provider ID firecrawl, display name Firecrawl, default priority below Exa and Tavily and above DuckDuckGo, user-adjustable ordering, default-disabled state until API key or self-hosted URL is configured, and retirement of exact stale residue "stale cited-search framing and older `newtools` wording" from owner/provider canon.
- PM MUST NOT silently switch between self-hosted Firecrawl and hosted/cloud Firecrawl; deployment mode, requested/effective adapter identity, and capability differences remain visible before fallback or recovery.
- Tavily heavy-mode settings are never defaults: `search_depth: "advanced"`, `include_raw_content: true`, and high `chunks_per_source` values are reserved for precision needs or fallback scenarios. Default runtime behavior uses lighter Tavily modes such as `search_depth: "basic"` or `"fast"` and lets PM's search-then-read heuristic handle depth through native Site Reader; heavier provider-side retrieval activates only after an insufficient lighter pass or an explicit user request.
- DuckDuckGo / DDG remains the enabled-by-default best-effort `/no-key` fallback. It has no official API, uses HTML scraping only, and is poor for JavaScript-heavy SPAs, so provider-capability disclosure must show the fallback/partial nature instead of presenting it as equivalent to API-backed providers.
- When Exa is primary but the user specifically wants keyword search, `adapter_hint: "firecrawl"` or `adapter_hint: "google"` may override the selected adapter for that operation. This hint is per-operation routing input, not a global provider-stack reorder.
- Models_System mirrors the web-operation input/capability surface without owning payload validation: `websearch` includes `sources` and `categories` for multi-source routing; `webfetch` exposes `pdf_mode: fast|auto|ocr` with default `auto`; `webextract` accepts JSON Schema draft-07 `schema` with a 50KB maximum and no external `$id` references; and webfetch/webcrawl change detection reports diff status on re-fetch.
- `webresearch` defaults `autonomous` to false and has three support tiers: PM-composed default, enhanced PM recipe, and provider-native agent. The research-session variant of `automation_session` follows the browser capability and three-tier permission model in `Plans/Section15_MVP_Promoted_Features_Spec.md` and `Plans/Tools.md`.

Fields:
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
- Firecrawl is disabled by default until explicitly enabled in Settings

Labels and values:
- websearch
- webfetch
- webextract
- webresearch
- webcrawl
- webmap

Rules:
- Firecrawl `webfetch` capability is not erased by Site Reader primacy
- Tavily `webfetch` capability is not erased by Site Reader primacy
- Exa `webfetch` capability is not erased by Site Reader primacy
- Firecrawl webfetch capability is not erased by Site Reader primacy
- Tavily webfetch capability is not erased by Site Reader primacy
- Exa webfetch capability is not erased by Site Reader primacy
- fallback-only
- Anthropic/OpenAI `websearch` support is `native (model)` / model-native, not `pm-composed`
- native (model)
- pm-composed
- DuckDuckGo `websearch` is `native-ish`
- DuckDuckGo `webresearch` is `pm-composed`
- DuckDuckGo `webfetch` / `webextract` remain PM-composed or partial rather than flattened to `unsupported`
- DuckDuckGo partial crawl behavior must not disappear
- display label `Google`
- Google is a pluggable adapter slot
- Google official search is not a strategic backend
- Google `webfetch` keeps the pm-composed support semantics from the ledger
- Provider ID
- `firecrawl`
- Display name
- `Firecrawl`
- Default priority
- below Exa, Tavily; above DDG (user-adjustable)
- Default state
- disabled (requires API key or self-hosted URL)
## 5. Per-Persona runtime preferences

<a id="PERSONA-MODEL-OVERRIDES"></a>

Personas describe behaviour, permissions, tools and Skills. They carry no model, provider preference, variant or thinking depth (MD2 NEITHER). `temperature` and `top_p` remain optional capability-filtered answer controls; unsupported controls are recorded as skipped.

Compatibility readers accept old PERSONA.md `default_platform`, `default_model`, `default_variant` and `reasoning_effort` fields as inert source data, warn that model selection moved to Settings > Models or the run's picker, and preserve the original file for inspection/export. They never use these fields to select a route, silently copy them to a shared default, or write them on a new/edit save. Protected built-ins remain protected. Imports and transfers disclose omitted retired fields and require the ordinary owner preview before writing any replacement.

ContractRef: ContractName:Plans/Personas.md#PERSONA-SCHEMA, PolicyRule:Decision_Policy.md§2, ContractName:Plans/Prompt_Pipeline.md#PROVIDER-CAPABILITY-FILTERING

---

## 6. Variants system


<a id="VARIANTS"></a>

### 6.1 Definition

A **Variant** is a named model preset that the user can quickly switch between. Variants provide a fast way to cycle through models without editing config.

### 6.2 Built-in variants

Puppet Master ships with a set of built-in variants based on available providers:

| Variant name | Target model | Description |
|-------------|-------------|-------------|
| `default` | Per selection priority (§2) | The system-selected model. Always available. |
| `fast` | Smallest/cheapest available model | Optimized for speed and cost. |
| `powerful` | Largest/most capable available model | Optimized for quality. |

Built-in variants resolve dynamically from allowed, runnable provider/model routes. If a target is unavailable, resolution falls back to `default` with requested/effective disclosure. `fast` means the smallest eligible model currently available. Naming and Teach evaluate that choice each time, with Teach's no-silent-costly-fallback guard (MS-117) also enforced when no small model exists; this does not grant a title-model substitution after its request is frozen.

### 6.3 Custom variants

Users can define custom variants in config:

```toml
[[variants]]
name = "my-variant"
model = "anthropic/claude-sonnet-4"
effort = "high" # Illustrative value; the selected route must offer it.
description = "My preferred model for code review."

[[variants]]
name = "cheap"
model = "openai/gpt-5-mini"
description = "Budget-friendly option."
```

| Field | Required | Type | Description |
|-------|----------|------|-------------|
| `name` | **Required** | `string` | Unique variant name. Regex: `^[a-z][a-z0-9-]{0,30}[a-z0-9]$`. |
| `model` | **Required** | `string` | Model identifier in `provider_id/model_id` format. |
| `effort` | Optional | `string` | Requested thinking depth from the shared picker's supported choices for this route and model. Omit when no explicit depth is selected. Older entries without this field have no explicit depth request. |
| `description` | Optional | `string` | Max 200 characters. |

### 6.4 Disabling variants

Built-in and custom variants can be disabled:

```toml
[variants_disabled]
"fast" = true
```

Disabled variants do not appear in the model picker or variant cycling UI.

### 6.5 Variant cycling

The user can cycle through enabled variants via:
- A keybind (configurable, default unbound).
- The model picker dropdown in the Chat panel.
- The command palette.

Picking or cycling to a preset selects its model and any saved `effort` as a priority-1 run/session choice. Resolve the requested effort against the effective route under the existing Models effort policy. Presets and nicknames are shortcuts, never additional precedence sources. There is no persistent `config.default_variant` or Persona preset default. Compatibility readers retain the old key as inert source data and explain its removal; they do not select a model from it. A saved chat/session choice remains local to that chat/session and never becomes an Everywhere default.

### 6.6 Per-Persona variant overrides


Per-Persona variant overrides are retired by MD2 NEITHER. `default_variant` is compatibility-read only and cannot preselect a model. Preset selection in a run's picker or through the preset key remains available.

ContractRef: ContractName:Plans/Personas.md#PERSONA-SCHEMA

### 6.7 Model aliases (friendly names)


Model aliases are optional friendly names that resolve to canonical model identifiers (`provider_id/model_id`) during model override parsing (for example, natural-language `model_override` in media generation).

Deterministic alias resolution requirements:
- Alias keys MUST be normalized by lowercasing and collapsing spaces/underscores/hyphens.
- Resolution order for user-provided model text is: alias → exact model id → exact display name.
- If no match is found, the caller receives a model-unavailable result from the requesting subsystem.

Aliases and variants are distinct concepts: aliases are lookup keys for model resolution, while variants are named model presets selected by the user.

**The Settings list (DL-479).** Settings › Models › Presets and nicknames has one **Model nicknames** list, `ai.models.model-alias`, for chat and media models; Media has no nickname setting of its own.
- **A line** is a nickname and the model it means, stored as the canonical `provider_id/model_id` with no depth: a preset, not a nickname, is where a model plus depth lives. The model is chosen with the shared chat model picker as an overlay, under the same rules as a model row: an exact typed name passes one small call before saving, and a refusal or unreachable service saves nothing.
- **Built-ins:** the §6.8 built-ins are listed in the same list, marked built in. A line whose normalized nickname matches one replaces it for lookup, and removing that line brings the built-in back. The stored value holds only the person's own lines; its default is `{}`.
- **Refusals:** a second nickname that normalizes the same as one already in the list at that level is refused, with the reason. A nickname that equals an exact model id is refused, with the reason, because it would hide that model. A nickname never proves the model is available (§6.8).
- **Levels:** Everywhere is the home and a project may have its own lines; there is no Computer or Device value. Each nickname resolves on its own: a project's line wins for that nickname, and nicknames set only Everywhere still apply in the project. Typing a nickname in chat still works, through the resolution order above.
- **Older values:** a value saved in this row's former shape (one nickname kept inside a model's record) reads as that model's line Everywhere, under the same refusals. The retired Media box `media.image.model-aliases` is a compatibility read into this list (`Plans/settings_inventory.json` `compatibility_reads`): the person's own entries merge at the same level; an entry drops only when its normalized nickname and its resolved canonical model both equal a shipped built-in pair, so the same nickname naming another model is the person's override and merges, and an entry whose model can't be resolved unambiguously is listed for review; a Computer-level entry is shown once for review and never applied silently, and on a clash the Model nicknames entry is kept and the other is listed.

### 6.8 Canonical media model alias table


<a id="MEDIA-ALIASES"></a>

The following aliases are registered by default for media-generation models. They are resolved by `media.generate` `model_override` (§2.3 of `Plans/Media_Generation_and_Capabilities.md`) and by any other model-override surface that uses alias resolution. Alias registration is not provider availability proof: the resolved provider/model route must still appear in the selected provider catalog and satisfy media artifact E2E proof before the route is green. Current Antigravity CLI proof does not list Nano Banana/Nanobanana media models; arbitrary `--model "Nano Banana"` prompt success falls back and is not support evidence.

| Alias (normalized key) | Canonical model ID | Kind(s) |
|------------------------|--------------------|---------|
| `nano banana` | `gemini-2.5-flash-image` | image |
| `nano banana pro` | `gemini-3-pro-image-preview` | image |
| `veo fast` | `veo-3.1-fast-generate-preview` | video |
| `tts flash` | `gemini-2.5-flash-preview-tts` | tts |
| `tts pro` | `gemini-2.5-pro-preview-tts` | tts |

Alias keys are normalized per §6.7 rules (lowercase, collapse spaces/underscores/hyphens). Implementations MUST ship these aliases in the default alias registry; users MAY add or override aliases in the one Settings list, Model nicknames (`ai.models.model-alias`, §6.7), which shows these built-ins marked built in. Overrides can affect lookup, not capability truth; provider/model support still comes from catalog metadata plus route-specific verification.

ContractRef: ContractName:Plans/Media_Generation_and_Capabilities.md#MEDIA-GENERATE, PolicyRule:Decision_Policy.md§2

ContractRef: ContractName:Plans/Media_Generation_and_Capabilities.md#MEDIA-GENERATE, PolicyRule:Decision_Policy.md§2

---

## 7. GUI requirements
<a id="GUI-MODELS"></a>

Model selection surfaces must distinguish human-friendly labels from canonical stored ids.

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/DRY_Rules.md, ContractName:Plans/Prompt_Pipeline.md

### 7.1 Model picker (Chat panel)

The chat model picker shows:
- primary label: cleaned model name for readability
- secondary label: runtime platform when needed for disambiguation
- capability indicators where available

Rules:
- selecting a model in a run creates a priority-1 requested override; Settings pickers save only their declared defaults scope.
- Every Settings model picker reuses the chat composer picker as ACD-438 defines it: one open picker keeps the model list visible while showing the selected route’s supported depth levels beside the list on desktop and inside the same picker on phone. Model and depth are chosen and committed as one atomic value; the same picker stays open throughout model and depth choice. A model without supported levels shows none, and unknown capability stays unknown. The picker floats without moving page content and creates no separate thinking-depth Settings row.
- offer only depth levels proven for that concrete route; a model without levels shows none. A typed/unlisted name offers none until route-specific use or retest proves the levels.
- an exact unlisted name is tested with one small call on the chosen service/account before saving (WL4 B). A refusal or unreachable/indeterminate service saves nothing and preserves the prior selection. Success proves only name acceptance, not vision, effort, tools or other features. Unknown capabilities remain unknown until separately proven.
- if two runtime surfaces expose the same canonical model id, the picker must show the concrete runtime surface on the secondary line.
- the detailed inspector must always expose the exact raw canonical model id.

ContractRef: ContractName:Plans/assistant-chat-design.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/usage-feature.md

### 7.2 Settings > Models

One **Default models** list has **Everywhere** and **This project** tabs on this same page. No project omits the latter. Every row uses the chat model/depth picker; the saved explicit value is one model selection with concrete provider/runtime route, canonical model id and optional supported effort. Inherit follows the entire model/depth pair of the named source; no cross-level field merge. A blank row names both its source and the model/depth that source resolves to now, never an unexplained Default.

| Row | Left alone |
|---|---|
| Everyday model | Declared Everywhere/factory everyday model |
| Planning and supervising; Everyday building; Design and layout; The hardest jobs; Checking finished work | Everyday model |
| Easy, routine jobs | Everyday building, only for small, low-risk, non-design implementation; never checking work |
| Naming new chats | Smallest allowed runnable model; Off remains available |
| Explaining things to you | Smallest allowed runnable model, with MS-117's disclosed fallback guard |
| Back Seat Driver | Checking finished work |
| Making pictures; Making videos; Reading text aloud; Making music and sounds | No route until chosen; each generation row appears when its media kind is enabled |
| Reading pictures | Automatic eligible vision model, the first bridge choice; automatic policy-permitted fallback is disclosed |

Helpers have no separate model or depth row. A parent may choose any available model and supported effort for a child, where available means allowed and runnable under parent/managed/provider/account policy ceilings; absent that choice, resolve the normal job/everyday defaults. Model size alone creates no new ceiling. Personas and commands carry no model defaults. Goals use their ordinary chat choice and a Review's sheet supplies its own checking choice.

Presets and nicknames remain under the list, the nicknames as the one Model nicknames list for chat and media models (§6.7); More options retains answer controls, capability/cache controls and the visible What actually ran link to run history. Service tried first belongs in Limits & switching. Settings must show:
- provider/runtime grouping
- concrete runtime surface availability
- current defaults and their source
- supported image-generation model/route rows with support state, verification state, proof or gated reason, and engine-picker eligibility
- availability or capability gaps without inferring unsupported when discovery is merely silent or stale
- model discovery `/state`, including whether stale cached models remain visible while refresh runs, whether a single provider refresh failed, and whether progress is partial or complete.
- explicit actions for `Refresh Models` and `Refresh Providers`; initial connect, reconnect, and app boot/profile activation may refresh automatically, but user-triggered refreshes stay visible and scoped.
- `Edit Threshold` opens the most-local applicable override and discloses whether that value overrides the provider default or model default.

ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Provider_OpenCode.md, ContractName:Plans/storage-plan.md

Settings shows route-specific image-generation rows for OpenAI API-key `gpt-image-2`, Responses `image_generation`, mandatory OpenAI/Codex subscription-backed image generation, MiniMax `image-01`, and Gemini Direct. The engine picker enables only exact routes the media owner reports as verified and eligible under `Plans/Media_Generation_and_Capabilities.md#MGAC-094`. Disabled, capability-gated, and unverified rows show their state with selection disabled. Antigravity OAuth/internal `gemini-3.1-flash-image` appears in capability metadata as `capability_gated`, with selection disabled even when local artifact proof exists. Public text-only `agy` rows remain visible in capability metadata and model details. Selection requires generated-media proof and eligibility for the exact row.

### 7.3 Variant and effort controls

Variant and effort controls remain runtime-qualified capability data.

Rules:
- effort support is never inferred solely from model-name similarity.
- unavailable, silent, or stale discovery should display `Unknown` instead of asserting `Unsupported`.
- the GUI must keep requested and effective reasoning/effort selections distinct when a runtime clamps or ignores them.
- Provider/model `/features` metadata may expose thinking-related controls as provider-specific option names. Active providers must declare those names per provider/model; retired Gemini CLI `thinkingLevel` and `thinkingBudget` terms remain source-lineage examples only. PM records thinking effort as runtime-qualified capability data rather than hardcoding a universal effort enum.
- Any legacy consumer wording in `Plans/assistant-chat-design.md` or `/assistant-chat-design.md` that treats Gemini effort or Cursor effort as universally unsupported is superseded by this runtime-qualified capability rule.

ContractRef: ContractName:Plans/Contracts_V0.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/FinalGUISpec.md


### 7.4 Detailed inspectors

Detailed inspectors show the exact raw canonical model id, concrete runtime surface, and any effective reroute or clamp the provider performed.

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/usage-feature.md, ContractName:Plans/storage-plan.md
## 8. OpenCode baseline and Puppet Master deltas

<a id="BASELINE-DELTAS"></a>

Per `Plans/OpenCode_Deep_Extraction.md` §7H and §9H:

### 8.1 Baseline

OpenCode uses `provider_id/model_id` format with `parseModel()` splitting on the first `/`. Default model selection: config `model` field → last used (`model.json`) → internal priority sort. Model options via `config.provider.<id>.options` and provider-specific loaders. Variants are built-in + custom, cycling via keybind. Per-agent model overrides via `agent.<name>.model`. Provider transform layer handles per-provider normalization. Overflow detection via regex patterns on error messages.

### 8.2 Puppet Master deltas

1. **Model identifier format:** Same as OpenCode (`provider_id/model_id`). No delta needed.
2. **Owned priority list:** §2 defines one fixed order; legacy `config.model_priority` is an inert compatibility input.
3. **Persona boundary:** OpenCode agent model settings are import/source data only; PM Personas carry no model default.
4. **Preset selection:** Presets select a model for the active run/session; persistent default variants retire.
5. **Provider transform in Rust:** OpenCode's transform layer is TypeScript. Puppet Master implements equivalent normalization in the Rust provider facade.
6. **GUI model picker:** OpenCode's TUI has a basic model selector. Puppet Master provides a full model picker dropdown in Chat, a dedicated Models settings tab, and model/depth default editing on one list.
7. **Overflow detection:** OpenCode uses regex-based detection across 12+ providers. Puppet Master ports these patterns to Rust and integrates with auto-compaction.

ContractRef: ContractName:Plans/OpenCode_Deep_Extraction.md

---

## 9. Acceptance criteria

<a id="ACCEPTANCE"></a>

These criteria are testable assertions that MUST hold for any conforming implementation.

ContractRef: ContractName:Plans/Models_System.md, ContractName:Plans/Progression_Gates.md

<a id="AC-MOD01"></a>
**AC-MOD01:** Model identifiers MUST use the `provider_id/model_id` format. `parseModel()` MUST split on the first `/` only.

<a id="AC-MOD02"></a>
**AC-MOD02:** Model selection MUST follow the priority chain in §2 deterministically. Given identical inputs, the same model MUST be selected.

<a id="AC-MOD03"></a>
**AC-MOD03:** Persona and command saved model fields MUST be compatibility-read only and MUST NOT participate in model selection.

<a id="AC-MOD04"></a>
**AC-MOD04:** An old Persona model preference is disclosed as retired and never blocks or changes the run; normal defaults apply.

<a id="AC-MOD05"></a>
**AC-MOD05:** Built-in variants MUST resolve dynamically based on available providers. An unavailable variant MUST fall back to `default`.

<a id="AC-MOD06"></a>
**AC-MOD06:** Custom variants MUST validate unique name and canonical model identifier and round-trip a supported selected `effort`. Older entries without `effort` carry no explicit depth request. Their model and depth use the shared picker: a typed exact name must pass one small call before a new save; refusal or unreachable service saves nothing. Existing unavailable presets remain inspectable with a warning and obey disclosed runtime fallback, but a warning alone never authorizes saving a new unvalidated name.

<a id="AC-MOD07"></a>
**AC-MOD07:** The Chat panel model picker MUST display all available models grouped by provider and support variant quick-switch.

<a id="AC-MOD08"></a>
**AC-MOD08:** The Settings Models tab MUST support per-model option editing and variant management (add/edit/disable/remove).

---

*Document created for planning only; no code changes.*
## 10. Persona Runtime Controls and Provider Capability Matrix (2026-03-06)


This addendum expands the Models system so Persona-driven runtime control is explicit, provider-aware, and visible to the user.

### 10.1 Persona-driven model/runtime control principle

A Persona may request temperature, top_p and provider-specific answer controls that do not select a model or effort. Model/provider/variant/depth preferences are retired. All supported controls still pass through the provider capability matrix and preserve skipped/clamped receipts.

### 10.2 Effective selection fields (cross-system runtime contract)


Effective model/runtime selection is part of the shared requested/effective identity contract.

Required cross-system fields are:
- `requested_platform`
- `effective_platform`
- `requested_model`
- `effective_model`
- `model_id_raw`
- `requested_variant`
- `effective_variant`
- `effort`
- `requested_auth_mode`
- `effective_auth_mode`
- `auth_family`
- `compact_threshold`
- `pool_scope`
- `effective_runtime`
- `effective_runtime_snapshot`
- `requested_account_policy`
- `requested_account_id?`
- `requested_account_binding?`
- `effective_account_id?`
- `effective_provider_identity?`
- `account_switch_reason?`
- `execution_role`
- `selection_reason`

ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Multi-Account.md, ContractName:Plans/Contracts_V0.md

Rules:
- model selection does not collapse provider/account identity, execution role, and operational identity into one field
- support and disclosure must show whether a requested control was honored, skipped, or clamped
- same-provider accounts are not interchangeable for selection or history purposes

ContractRef: ContractName:Plans/Decision_Policy.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/usage-feature.md
### 10.3 Selection precedence (expanded)

The effective selection consumes exactly the source order in §2 and MS-005/MS-099: explicit run, scoped owner, surface/stage, manually selected account, This project, Everywhere/factory. What you pick for a run wins; then the account's own default if you sent the run to that account; then this project's list; then Everywhere.

The technical build and page defaults keep their existing owners. A command or Persona contributes no model. Same inputs and availability must produce the same result; historical source-order versions remain readable without reinterpretation.

### 10.3A Direct coding-plan provider surfaces

`Alibaba Coding Plan`, `MiniMax M Plan`, and `Z.AI Coding Plan` are direct-provider architectural surfaces in PM's provider/model selection model.

Rules:
- direct-provider architectural direction for `Alibaba Coding Plan`, `MiniMax M Plan`, and `Z.AI Coding Plan` is strong enough to model now by using OpenCode as the implementation reference while confirmatory post-build verification remains pending
- these are coding-plan-branded products, so PM must preserve the product label such as `Alibaba Coding Plan` as a selectable/runtime-facing surface instead of collapsing it into an unbranded vendor family
- if the same provider family offers both coding-plan and pay-as-you-go products, GUI recommendation and picker surfaces must keep both products visible as separate selectable/runtime-facing account or provider entries rather than smoothing them into one vendor label
- each surface still resolves through requested/effective runtime, model, effort, account, and capability disclosure rather than through a loose vendor-family `platform` label
- implementation-reference status does not make OpenCode session identity, provider discovery, or provider-specific request shaping the PM canonical runtime identity
- direct-provider implementation follow-up must collect official primary-source auth and `/usage/quota` docs for Alibaba direct, MiniMax direct, and Z.AI direct; this confirmatory follow-up refines provider detail but does not block the core direct-provider architecture.
- `Z.AI Coding Plan` readiness validates both API key state and provider reachability/model-discovery readiness (`/model-discovery`) before PM treats the surface as ready.

ContractRef: ContractName:Plans/Provider_OpenCode.md, ContractName:Plans/Multi-Account.md, ContractName:Plans/Prompt_Pipeline.md

### 10.3.1 Interview GUI/UI/UX Gemini preference (surface default)

The Gemini preference for Interview is a **surface/stage default**, not a Persona-wide default.

Trigger conditions:
- active surface = `interview`
- current Interview phase is `product_ux` **or** the Interview state has `has_gui = true`
- active stage is one of `questioning`, `research`, `drafting`, or `review`
- no explicit run-envelope or stage override already selected a different platform/model

Behavior:
- if a Gemini transport is configured, available, and supports the required controls for the current stage, Gemini becomes the default platform/model source at precedence level 3 ("surface/stage default")
- validation stages do **not** auto-switch to Gemini unless the user or a stage override explicitly requests it
- if Gemini is unavailable or fails capability checks, selection falls back to the normal precedence chain with no special-case retry loop

Persistence / visibility:
- the resolved selection reason MUST mention the Interview GUI/UI/UX preference when it wins (for example: `Interview GUI stage default: Gemini`)
- when the preference is skipped, the reason MUST record why (for example: `Gemini unavailable` or `explicit user override`)

<a id="PERSONA-CAPABILITY-MATRIX"></a>
### 10.4 Provider Persona Capability Matrix (canonical support states)


Capability and effort evaluation must be performed per runtime surface, not by loose provider-family assumptions.

ContractRef: ContractName:Plans/CLI_Bridged_Providers.md, ContractName:Plans/Provider_OpenCode.md, ContractName:Plans/Run_Modes.md

Day-one supported runtime/API-family surfaces for this change set:

| Surface | Class | Key notes |
|---|---|---|
| `codex` direct | direct-provider | Explicit API-family selection may be required. |
| `copilot` direct | direct-provider | Native subagent billing/routing behavior is special and not freely mixed from non-Copilot parents. |
| `opencode` server | server-bridged | PM child runs map to OpenCode session lineage additively. |
| `alibaba-coding-plan` direct | direct-provider | Effort and API-family behavior must be treated as provider-specific, not assumed OpenAI-equivalent. |
| `zai-coding-plan` direct | direct-provider | Same requested/effective runtime and effort rules apply; `zai-coding-plan` is the product label while `zai_coding_plan` is the family mapping token. |
| `minimax-coding-plan` direct | direct-provider | Same requested/effective runtime and effort rules apply; source docs include `https://platform.minimaxi.com/docs/coding-plan/intro`. |
| `gemini` direct | direct-provider | Active Gemini Direct API runtime surface. |
| `antigravity-cli` | CLI-bridged | Active multi-model Google-owned CLI-runtime surface replacing Gemini CLI. |
| `gemini-cli` | retired/source-lineage | Not an active runtime surface; retained only for migration/currentness audit. |
| `claude-code-cli` | CLI-bridged | CLI-bridged capability set and runtime controls. |
| `cursor-cli` | CLI-bridged | CLI-bridged capability set and runtime controls. |

ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Commands_System.md, ContractName:Plans/FinalGUISpec.md

Matrix rules:
- `gemini` direct and `antigravity-cli` are separate active surfaces even when grouped by a higher-level provider family; retired `gemini-cli` must not be selected.
- effort support is evaluated per surface.
- tool-schema normalization and loop-control behavior may vary by surface.
- provider-native agent or session files are not PM runtime canon.
- Copilot-native subagent routing remains a special policy path, not a general per-member crew mixing behavior.

ContractRef: ContractName:Plans/Provider_OpenCode.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/orchestrator-subagent-integration.md
### 10.4.1 Capability evaluation granularity

The matrix in §10.4 defines the **transport-level baseline** only. Effective Persona-control support for a specific run MUST be computed as the intersection of:

1. **transport support** from the Provider Persona Capability Matrix,
2. **model-level support** from discovered model metadata / provider capability metadata,
3. **runtime constraint support** from the selected variant or provider runtime path.

This is required because a control may be supported by a provider transport in general but unavailable for a specific model.

Provider-family transforms, provider-specific API-shape mismatch handling, and API routing follow the same granularity:
- PM must keep adapter policy explicit and must not assume one generic direct-provider loop is sufficient for all model families; OpenAI-like providers therefore use per-surface API-family routing, including explicit `responses` vs `chat` vs `model-language` / plain language model primitive selection, rather than one universal OpenAI-compatible surface.
- `Gemini/Vertex` surfaces need stricter `tool-schema` normalization and schema sanitization requirements than generic JSON Schema before PM treats tool calls as equivalent across transports; sanitizer evidence must preserve `anyOf`/combiners and numeric enums with issue refs `#14788`, `#12908`, `#12827`, and `#12911`.
- upstream provider identity remains explicit where relevant; examples include `google`, `anthropic`, and `openai-compatible`, and bridge/runtime adapters freeze that identity in effective disclosure instead of collapsing it into the PM runtime platform label.
- for Antigravity CLI and other active provider-side routers, PM should prefer explicit model selection, disable or constrain provider-side routing where feasible, tolerate/observe any remaining internal routing, and surface any `/observe` state rather than allowing silent provider-side model changes without requested/effective model disclosure. Gemini CLI router wording is retired/source-lineage only.

Direct coding-plan provider identities:
- `Alibaba Coding Plan`, `MiniMax M Plan`, and `Z.AI Coding Plan` are user-visible provider names in the same direct-provider `/runtime` bucket as `GitHub Copilot`, `Codex`, and `Gemini`; `MiniMax Coding Plan` survives only as a former-name/search alias (DL-259), and they are not CLI-bridged surfaces merely because they use provider SDK adapters.
- `MiniMax` direct coding-plan entries `minimax-coding-plan` and `minimax-cn-coding-plan` use env `MINIMAX_API_KEY` and AI SDK (`ai-sdk`) npm/provider transport `@ai-sdk/anthropic` through the `/anthropic` adapter family.
- `Z.AI`/Zhipu direct coding-plan entry `zhipuai-coding-plan` uses env `ZHIPU_API_KEY` and AI SDK (`ai-sdk`) npm/provider transport `@ai-sdk/openai-compatible` through the `/openai-compatible` adapter family.
- The Z.AI base API is `https://api.z.ai/api/coding/paas/v4`; historical source spelling `//api.z.ai/api/coding/paas/v4` normalizes to that HTTPS URL. Z.AI Coding Plan also has a coding-plan-specific endpoint and plan-dependent quota/reset behavior, so `/reset` timing and quota displays must be treated as provider-plan facts rather than generic OpenAI-compatible defaults.
- Provider-family mappings include `zai_coding_plan` / `zai-coding-plan` -> `direct_api` family `zai`, `gemini_direct` -> family `gemini`, `alibaba_coding_plan` -> `direct_api` family `alibaba`, and `minimax_coding_plan` -> `direct_api` family `minimax`; MiniMax Coding Plan source docs include `https://platform.minimaxi.com/docs/coding-plan/intro`.

Examples:
- `reasoning_effort` may be supported by a provider transport but unavailable for the selected model.
- `temperature` may be supported for direct API calls but unavailable through a narrowed CLI transport path.
- a variant may force a model switch that changes effective support.

### 10.4.2 Derived control rule: `talkativeness`

`talkativeness` controls how verbose or concise the model's responses should be at the instruction layer.

Scale (the six `PERSONA.md` values `Plans/Personas.md` §3.2 defines):
- `talk_a_lot_more` = verbose, teaching-oriented, high-context explanation,
- `talk_more` = detailed and explanatory,
- `talk_a_little_more` = somewhat more explanation than the model's own,
- `model_default` = the model's own verbosity, the neutral value,
- `talk_a_little_less` = concise with light explanation,
- `talk_less` = terse, code-only, minimal explanation.

Default:
- the system default is `model_default`; the stored Persona value is one of the six names and is never a number.

Derivation rule:
1. user preference setting,
2. mode overlay,
3. explicit per-thread override.

Mode overlay defaults:
- plan mode → `talk_more`
- ask mode → `model_default`
- agent mode → `talk_a_little_less`

Rules:
- the effective `talkativeness` value is derived after applying the mode overlay and then any explicit per-thread override,
- `talkativeness` maps to system-prompt instructions that control response length, amount of explanation, and expected detail level,
- some model families follow terse instructions more reliably than others, so PM MAY adjust the instruction mapping per model family while preserving the same user-visible scale.

`talkativeness` is a Persona instruction-layer control rather than a transport sampling knob.

Canonical implications:
- `persona_talkativeness` does **not** require its own transport matrix row.
- it is always expressed through prompt construction and response-style instructions, not through provider-native temperature/top-p semantics.

### 10.4.3 Canonical capability snapshot source

The Provider Persona Capability Matrix is not prose-only. GUI disclosure and runtime filtering MUST resolve support state from one canonical machine-readable snapshot contract.

Canonical snapshot shape:
```json
{
  "provider_id": "cursor",
  "transport": "CliBridge",
  "model_id": "anthropic/claude-sonnet-4",
  "variant": null,
  "context_window_tokens": 200000,
  "max_input_tokens": 180000,
  "max_output_tokens": 64000,
  "effective_context_window_tokens": 180000,
  "fallback_chain": [
    {
      "rank": 1,
      "provider_entry_id": "cursor",
      "model_id": "anthropic/claude-sonnet-4",
      "candidate_source": "config_default",
      "eligibility_state": "eligible",
      "capability_delta_refs": [],
      "selected": true
    }
  ],
  "controls": {
    "persona_prompt_body": {
      "state": "supported",
      "reason": "provider accepts system/rules prompt injection",
      "source": "documented"
    },
    "reasoning_effort": {
      "state": "unsupported",
      "reason": "transport does not expose an effort knob",
      "source": "documented"
    }
  }
}
```

Rules:
- MS-083 binds this shape to the following field types. The token limits use the types in §3.3.1. The snapshot's
  `provider_id`, `transport`, `model_id`, `capability_snapshot_id`, `provider_entry_id`, `runtime_surface_id`,
  `source_kind`, `verification_state` and `staleness_state` are strings. `variant` is a string or null.
  `source_refs[]` is an array of strings and `observed_at_utc` is a UTC date-time string.
- `controls` is an object keyed by control name. Each control has `state` and `reason` strings and a `source`
  string with the three values below. The snapshot's `fallback_chain` is an ordered array of objects with
  integer `rank`, string `provider_entry_id`, `model_id`, `candidate_source` and `eligibility_state`, a string
  array `capability_delta_refs`, boolean `selected` and a string `rejection_reason` when a candidate is rejected.
- `boot_refresh_enabled` is boolean, `model_catalog_status` is a string, `last_model_refresh_at` is a date-time
  string when observed, and `selectable_unit_ids[]` is an array of string IDs.
- Runtime and GUI decision disclosure read the shared resolver record for the decision being shown. For an
  activated run, the immutable `requested_effective_runtime` record named by `run.started`'s
  `requested_effective_snapshot_ref` pins that decision via `models_resolution_ref`. The resolver record's
  `capability_snapshot_ref` points to the capability snapshot it read. The resolver record carries the
  requested/effective platform and model IDs (strings where set), the MS-135 string aliases
  `requested_model_id`, `requested_provider_id?` and `resolved_model_id`, boolean `fallback_used`, and the
  optional string codes `selection_reason.fallback_reason`, `substitution_reason` and `clamp_reason`.
  The capability snapshot carries the support, limits, provenance and fallback-candidate evidence above.
- The canonical effective support state for a run is the intersection of transport support, model metadata, and variant/runtime-path constraints.
- Provider/model catalog snapshots carry `boot_refresh_enabled`, `model_catalog_status`, `last_model_refresh_at`, and `selectable_unit_ids[]` / `selectable_unit_ids` so boot-time refresh, stale catalog state, and the selectable units tied to a catalog entry remain inspectable.
- Capability resolution records may include `resolved_capability_deltas[]`, `pool_scope`, and `provider_entry`; `pool_scope` can be `provider_entry` when capability differences must be pinned to the concrete runtime surface rather than a provider family.
- Runtime model/effort controls and the Persona editor obtain the same capability snapshot, but the Persona editor exposes only its surviving non-model controls. Historical persona_reasoning_effort is an inert read alias, never a Persona setting; current reasoning_effort is run-owned. The example’s config_default is the Everywhere/factory model source, not a Persona preference.
- A cached copy MAY be persisted for performance, but the cache is derivative; the canonical source is the shared capability resolver plus its provider/model metadata inputs.
- Every control disclosure shown to the user MUST be derivable from this snapshot without ad hoc UI-only logic.
- `source` MUST be one of `documented`, `empirical`, or `inferred` so future verification work can distinguish hard facts from provisional assumptions.

Account-routing capability fields are part of the same canonical snapshot when a provider participates in multi-account-related selection, account switching, or pressure routing. Provider capability modeling for those paths is explicitly required and MUST expose:

| Fields | Type and value domain |
| --- | --- |
| `supports_multi_account`, `supports_threshold_switch`, `supports_hard_exhaustion_detection`, `supports_rate_limit_detection`, `supports_reset_countdown`, `supports_manual_set_active`, `supports_cooldown`, `supports_retry_budget`, `supports_role_scoped_account_pools` | Booleans. |
| `quota_signal_sources[]` | Array of string kinds from the shared `signal_source_kinds[]` vocabulary, specialized to quota/account pressure, closed to `direct_provider_quota`, `structured_runtime_output`, `provider_heuristic`, `error_hint` and `local_rollup`. Canon states the five sources: Usage's UF-022 family-pooling rule and the active shared-provider posture in Plans/usage-feature.md name direct provider quota signals, structured runtime output, provider heuristics, error hints and local rollups; the serialized member names are drafted from them and this list is the complete set. |
| `account_identity_kind` | String code, closed to `account`, `team_or_organization`, `billing_entity`, `project` and `api_key`: the identity a provider route keys its quota to. Drafted from the auth/setup contexts the Plans/usage-feature.md family-pooling table names per provider entry (subscription/account rows, team-admin reporting, billing/entity context, Google project attribution, direct API keys); canon names no code list. |
| `quota_signal_confidence` | String code on the shared `signal_confidence` axis, closed to `authoritative`, `structured`, `heuristic` and `local_only`. Canon: the axis and its four values are locked by Plans/00-plans-index.md's signal_confidence rule; the quota specialization reuses them and adds no value. |
| `switch_boundary` | String code: the point at which the route may hand off to another account, bound to MA-018's attempt/message boundary rule in Plans/Multi-Account.md, so switching happens only at attempt/message boundaries and never mid-attempt, and a soft-threshold crossing during a turn leaves the current attempt on its account. Pressure, manual actions and reason codes stay in their own fields (`supports_threshold_switch`, `supports_hard_exhaustion_detection`, `supports_manual_set_active`, `supports_cooldown` and the persisted `reason_codes[]` family), never here. Its value set has provenance: gap; gap_note: MA-018 states the boundary rule and names no code list for this field, so the closed set remains open for the Multi-Account owner. |
| `provider_limit_notes?` | Optional text string. |

The generic signal axes remain `signal_source_kinds[]` and `signal_confidence` for signal sources/confidence. `quota_signal_sources[]` plus `quota_signal_confidence` are the quota/account-pressure specialization of those axes for account-pressure interpretation. The resolver treats these as provider capability metadata, not account state. `retry_budget?`, `cooldown_until?`, and `reset_at?` may appear on account-health records only when the capability snapshot says the provider path supports or can infer those facts. A provider path that lacks cooldown/retry-budget support or reset countdown support MUST disclose `unsupported`, `opaque`, `inferred`, or `stale` rather than pretending the provider account pool is safely switchable.

Bridge note:
- `talkativeness` remains governed by the derived-control rule in §10.4.2 and therefore only appears in the snapshot when a concrete prompt-construction policy records the effective value for disclosure/debugging.
- its effective support is derived from `persona_prompt_body`.
- if a provider path can apply Persona prompt-body instructions, it can apply `talkativeness`.
- if Persona prompt-body injection is bypassed or unavailable, `talkativeness` MUST be recorded as skipped with the same provider/model disclosure rules as other Persona controls.

GUI gating and runtime disclosure MUST use this derived rule rather than inventing a second inconsistent source.

### 10.5 Unsupported control disclosure rules

If a Persona requests a control the active provider cannot honor:
- do not silently ignore it,
- do not show it as applied,
- record it in `skipped_persona_controls[]`,
- record the reason and provider,
- and expose that status in UI.

Example skipped control records:
- `temperature`: `unsupported by Claude Code transport`
- `top_p`: `unsupported by Cursor CLI transport`
- Retired Persona reasoning_effort is disclosed as inert old-data inspection, never attempted as a Persona control. A run-requested effort that cannot be honored is recorded by the separate requested/effective model-effort owner.

### 10.6 GUI disclosure requirements

Remaining Persona answer controls and run model/effort controls shown in GUI MUST reflect provider support state; no Persona model/depth field is offered:

- **supported:** editable normally
- **partially_supported:** editable with warning badge and explanatory tooltip
- **unsupported:** disabled with explanatory text

Example UI copy patterns:
- The run picker offers Reasoning effort only at route-proven levels; a model without proven levels shows none. Unknown support stays Unknown, and unsupported/clamped historical or explicit requests retain their outcome receipt. There is no Persona effort field.
- `Temperature` -> disabled on Claude Code with note `Not exposed in official Claude Code CLI settings.`

### 10.7 Runtime display requirements

All run surfaces must display effective runtime choices, not only raw configured values.

Minimum display requirements:
- Persona name
- selection reason
- effective platform
- effective model
- effective variant/effort when present
- indication of skipped controls when relevant

Example display:
- `Persona: Rust Engineer (Auto: Rust repo + code task)`
- `Model: Codex GPT-5.3 (Checking finished work default)`
- `Platform: Codex (Available)`
- `Skipped controls: temperature unsupported by provider`

### 10.8 OpenCode baseline note

OpenCode demonstrates the integrated runtime shape Puppet Master is adopting:
- role object carries prompt, model, variant, temperature, topP, permission, and options,
- selected role is resolved by name,
- role prompt is injected into system prompt assembly,
- role model and runtime options are applied before model call.

Puppet Master uses Persona for behaviour and remaining answer controls; provider-native model/variant fields are source evidence only. Model/depth defaults belong to Models §2/§7.2, with provider capability disclosure rather than an assumption that every backend honors every knob.

### 10.9 Acceptance criteria addendum

- Effective runtime state must distinguish requested vs effective vs skipped Persona controls.
- Runtime support outcomes must preserve the `requested_runtime` alongside whether the request was `substituted`, `clamped`, `blocked`, or `retried_on_fallback`.
- Unsupported controls must be visible in both editor UI and runtime UI.
- Provider capability matrix must be the shared source for editor gating and runtime disclosure.
- Chat/Interview/Builder/Orchestrator history/event views must show effective Persona/model/platform rather than only stored preferences.

<a id="MODEL-RETRY-POLICY"></a>
<a id="RETRY-POLICY"></a>

## Provider Failure-Class Alignment Addendum (2026-03-08)

Model/provider selection fallback remains separate from runtime retry classification.

Required clarifications:
- retired Persona model fields are inert compatibility reads and never choose or block a model
- provider execution failures that occur after selection must map into the shared runtime taxonomy, most notably `provider_transient` or terminal provider failure classes
- provider-level retry defaults must not silently override the shared runtime retry/backoff matrix
## Runtime Retry / Fallback Ownership Addendum (2026-03-09)

Model fallback and runtime retry are separate concerns.

### Ownership split
- model selection decides requested/effective provider/model before execution begins
- runtime policy decides whether an attempt is retried, remediated, blocked, or escalated after a classified outcome
- providers and adapters may not invent model-local retry loops that bypass runtime policy

### Required attempt snapshots


Each attempt MUST retain requested and effective model/provider identifiers so users can later explain why a blocked or failed attempt ran under a specific effective configuration.

### Fallback rule
Model fallback may change the effective model only through the shared model-selection contract, never as an implicit side effect of provider transient handling inside an already-running attempt.
## Requested/Effective Model and Retry Ownership Canonical Alignment (2026-03-09)

Requested/effective model resolution remains separate from runtime retry policy.

Rules:
- model/provider fallback may change the effective model only through the shared selection contract before execution begins
- runtime retries, remediation, and prerequisite-resumed work always occur as new attempts with new attempt snapshots
- providers/adapters must not hide model-local retry loops inside an already-running attempt
## Model Selection Versus Runtime Retry Ownership Consolidation Addendum (2026-03-09)


Model selection and retry ownership remain separate concerns.

Rules:
- attempt start persists stable requested/effective model snapshot identifiers
- retries and resumes do not silently change model identity unless the canonical runtime policy explicitly creates a new attempt with new snapshot IDs
- model fallback behavior MUST NOT rewrite blocked reason or retry classification semantics
- UI and artifact surfaces read model snapshot IDs from attempt records rather than inferring them from provider names alone
## Requested / Effective Model Snapshot Alignment


Requested and effective model/runtime fields must stay visible for child runs, crew members, and surfaced planning/runtime decisions.

ContractRef: ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/storage-plan.md, ContractName:Plans/assistant-chat-design.md

Child effort resolution order:
1. explicit child effort request
2. child Persona or task preference
3. weak parent hint
4. target-surface default

Rules:
- PM resolves canonical effort intent first, then translates it per target surface.
- remapped effort values remain visible as requested versus effective.
- explicit runtime surface requests do not silently fallback.
- implicit orchestrator-selected runtime surfaces may fallback, but the fallback reason must be visible.

Default Crew configuration belongs under the model/runtime settings surface.

Minimum Default Crew settings model:
- enable or disable Default Crew
- ordered list of crew members
- the lead, one of the members

The settings hold no model and no route (MS-097). The Crew sheet, which opens at each start, offers:
- per-member model selector
- per-member provider/runtime surface selector
- immediate normalization of the whole crew to `Copilot` when any member selects Copilot, because Copilot is a crew-level provider selection constraint and is not a per-member freely mixed provider in the default crew editor

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/assistant-chat-design.md, ContractName:Plans/CLI_Bridged_Providers.md

## Provider/model selection policy and audit addendum

This addendum elaborates how the canonical provider/model precedence owner section is surfaced through user-facing policy, capability gating, and audit trail details.

### Persona, execution-unit, and scope policy inputs


1. **Persona axis**: Users select behaviour, instructions and mutation_policy; the Persona supplies no model/provider/depth default.
2. **Execution Unit Type axis**: Different execution unit types (run, node, delegated_subagent) can have scoped policies (e.g., "use GPT-4 for run-level analysis, but Claude for node-level code generation").
3. **Scope axis**: Model defaults offer Everywhere and optional Project through SSYS-002/059; Computer remains execution context and a capacity ceiling, never an extra model-default store. Worktree/run/owner policies retain their narrower inputs and ceilings.

### Precedence chain for provider/model selection

Resolve through §2 and MS-005/MS-099 only. The order is explicit run, scoped owner policy, surface/stage default, manually selected account default, This project list, Everywhere/factory list. Missing sources fall through; eligibility, ceilings and cost gates always apply.

### Settings resolution and override semantics

`ai.models.resolution-policy` is retired. Conservative policy, Standard policy and Aggressive policy are compatibility-read names only; none may skip or add a rung. Old values are retained for inspection with a retirement notice and omitted from new saves and transfers. Presets are picker shortcuts, not another stored default or precedence policy.

### Provider capability and cost gating

- **Capability check**: Before selecting a provider, verify it supports the required model and inference parameters (context length, output length, reasoning mode, etc.).
- **Multi-account capability check**: Provider capability modeling MUST include multi-account-related behavior before any provider/account pool can be selected or switched. Required capability facts include `supports_multi_account`, signal sources/confidence, cooldown/retry-budget support, reset countdown support, and provider-specific limits that change account pressure interpretation or rotation safety.
- **Cost gating**: If a model exceeds the active Persona's cost budget, skip it and move to the next in the precedence chain. Only a model whose known cost is above the budget is skipped. A model whose price is unknown is not skipped by this gate and stays pickable; wherever that choice is shown (the resolver record's `selection_reason.alternatives[]`, the model picker and any settlement or receipt text) its price is shown as unknown (`cost_status` `unknown`), never as `$0.00` or as within budget (MS-135 `cost_budget` gate; DL-2604).
- **Fallback**: If all preferred models exceed budget or are unavailable, emit a concern (not a silent failure) and suggest cheaper alternatives or escalation.

Clamp/substitution decisions use the `clamp/substitution` reason-code family when the requested provider, model, effort, capability, instruction projection, or skill projection cannot be applied exactly.

Required `clamp/substitution` reason codes:
- `model_unavailable`
- `model_routed_by_provider`
- `model_substituted`
- `effort_unsupported`
- `effort_clamped`
- `auth_family_capability_clamped`
- `capability_unknown`
- `instruction_projection_partial`
- `skill_projection_partial`

Rules:
- `model_unavailable` and `model_routed_by_provider` distinguish PM inability to select a requested model from provider-side rerouting after PM dispatch.
- `model_substituted`, `effort_clamped`, and `auth_family_capability_clamped` are explicit `/substitution` evidence for requested/effective differences caused by model fallback, narrowed effort, or auth-family capability limits.
- `effort_unsupported` and `effort_clamped` distinguish unsupported effort controls from accepted-but-narrowed effort controls.
- `capability_unknown`, `instruction_projection_partial`, and `skill_projection_partial` remain inspectable so the UI does not present a fully honored model/capability/instruction state when PM only has partial or unknown evidence.

ContractRef: ContractName:Plans/Media_Generation_and_Capabilities.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/usage-feature.md

### Selection reason and audit trail


When a provider and model are selected, emit a `selection_reason` object:
```typescript
selection_reason {
  selected_provider: string,           // e.g., 'openai', 'anthropic', 'github'
  selected_model: string,              // e.g., 'gpt-4', 'claude-3-opus'
  precedence_tier: number,             // 1–6, using the versioned MS-005/099 source order
  fallback_reason?: string,            // If a fallback was triggered (capability, cost, unavailability)
  alternatives: Array,                // Element types depend on the resolver route (see below).
  selection_time_utc: string,          // When the decision was made
  execution_unit_id: string,           // Tied to the unit making the selection
  router_input_ref?: string,           // MS-135: present exactly when resolver_matrix_entry is "model_selection_router"
  selection_source_key: string,        // the winning source's own key: on the router branch, the routing policy the pinned router_input_ref names
  work_context: {                      // the actual work context, the four members WorkflowCommandContextV1 types
    server_id: string,
    execution_host_id: string,
    execution_environment_id: string,
    project_id: string | null,         // the actual Project ID in Project scope, null in app scope (CV-365)
  },
}
```

For non-router selection, each `alternatives[]` entry names a skipped model by `provider_id` (string) and
`model_id` (string), with `eligible` (boolean) and `exclusion_reason` (string reason code), as in MS-135 Example 2.
A ModelSelectionRouter result uses the MS-135 router alternative element contract and lists every candidate,
including the winner. Current `precedence_tier` values are integers in the range 1–6, and `selection_time_utc`
is a UTC date-time string.

MS-105 requires the winning selection source's key and the actual work Server, Host, Environment and
Project. The winning source's level needs no field of its own: `precedence_tier` already carries it in the
MS-005/099 1–6 order. `WorkflowCommandContextV1` in `Plans/shared_integration_runtime.schema.json`
types the work location for workflow command contexts as `scope.server_id`, `execution_host_id`,
`execution_environment_id` and `scope.project_id`. Under CV-365, Project scope records the actual Project ID
and app scope records Project as null. The audit context attachment is carried on `selection_reason` itself,
so every selection route binds it identically: `precedence_tier` (integer 1–6, the winning source's level),
`selection_source_key` (string, the winning source's own key: the winning tier's key on a direct selection, and on
the MS-135 branch the routing policy that the pinned `router_input_ref` names, while `resolver_matrix_entry` keeps
the route label and is not the source key) and `work_context` (an object with `server_id`, `execution_host_id` and
`execution_environment_id` strings and `project_id` string or null, the same four members
`WorkflowCommandContextV1` types). A ModelSelectionRouter decision carries `router_input_ref` and the
same `work_context`, and the MS-135 resolver record carries that same `work_context` for the decision, so a
router decision and a direct decision are read through one join rather than two.

This metadata is logged so inspectors and auditors can trace why a particular model was chosen and what constraints were active.

ContractRef: Primitive:Persona, Primitive:ExecutionUnitContext, ContractName:Plans/Executor_Protocol.md

## Owner / Consumer Map

This source-preserving standardization keeps the owner and consumer boundaries stated in the original document body. During this batch, `Plans/Models_System.md` remains the owner doc for the behavior described by its preserved sections, while cross-doc ownership follows the ContractRefs and boundary notes already present in the original text.

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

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

## Migration Coverage

Original hash: `c21e126a333195a8bcdc1cd0e36aeb481c934defeb85a72b60479c5b519f134c`.

Run-scoped proof artifacts:
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/original_hashes.json`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/coverage_map.jsonl`
- `Plans/.plan_migration/pds-20260611-002-atomize-planunits/anchor_aliases.json`

Phase 2B batch `phase2b-096-models-system-lines-1-400` atomized `Models_System-S0001` through `Models_System-S0025` into `MS-002` through `MS-023`. Phase 2B batch `phase2b-097-models-system-lines-393-792` atomized `Models_System-S0026` through `Models_System-S0050` into `MS-024` through `MS-073`. Phase 2B batch `phase2b-098-models-system-lines-781-1180` atomized `Models_System-S0051` through `Models_System-S0073` into `MS-074` through `MS-098`. Phase 2B batch `phase2b-099-models-system-lines-1171-1244` atomized `Models_System-S0074` through `Models_System-S0077` into `MS-099` through `MS-106` and dispositioned `Models_System-S0078` through `Models_System-S0081` as structural, retired bridge, or migration-coverage rows. `MS-001` is retired to `source_preserving_bridge_retired` migration-lineage compatibility. These batches did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and did not create WorkNodes, NodeSeeds, or executable build tasks.

## Ledger Compile Addendum - pldg-20260614-001

### MS-107 - Provider Model Precedence Owner Pointer Compile Addendum

```yaml
plan_unit_id: MS-107
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Models_System owns provider/model precedence, model availability, and provider/model selection semantics. Executor, WorktreeGitImprovement,
  orchestrator-subagent-integration, and Crosswalk consume this owner section when they need dispatch-time carry-through; they must not define
  independent provider/model precedence rules in empty owner stubs.
gui_related: true
gui_classification_reason: Provider/model precedence affects visible model selectors and settings, even though the owner rule is shared runtime metadata.
depends_on: [MS-001]
unblocks: []
acceptance_criteria:
  - Provider/model precedence stubs in adjacent docs point to Models_System or consume its PlanUnits.
  - Dispatch-time carry-through preserves requested and effective provider/model identity without creating a second precedence owner.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - manual provider/model owner review
risk_class: provider_model_precedence_drift
reasoning_tier: standard
context_scope: provider_model_precedence_owner
implementation_surfaces: [Plans/Models_System.md, Plans/Executor_Protocol.md, Plans/orchestrator-subagent-integration.md]
node_compile_hint: {mode: provider_model_owner_pointer, create_worknodes: false}
source_lineage:
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0070
  - pldg-20260614-001-part-2-cleanup-fable-audit:atom-0072
preserved_exact_tokens: ["Coverage blocker provider/model precedence owner section", "provider/model precedence", "dispatch-time carry-through", "requested_provider", "effective_provider", "requested_model", "effective_model"]
negative_constraints:
  - Do not make Executor or WorktreeGitImprovement replace Models_System provider/model precedence ownership.
owner_hints: [Plans/Models_System.md, Plans/Executor_Protocol.md, Plans/WorktreeGitImprovement.md, Plans/orchestrator-subagent-integration.md]
```

## Ledger Compile Addendum - pldg-20260616-001

### MS-108 - Goal Runtime Model Role Resolution Consumer

```yaml
plan_unit_id: MS-108
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  The Goal Runtime worker/planner/evaluator/verifier/adjudicator model-role cast, worker_default policy
  and certification-owned model selectors are retired with Goal V2. Goals use ordinary Assistant model
  selection; a separate Review chooses checking models through its invocation sheet. Models_System still
  owns requested/effective model identity and capability evidence. The old role words remain
  compatibility/source-lineage only, never active Settings or Goal-owned model policy.
gui_related: false
gui_classification_reason: Concrete model-role resolution and capability evidence are backend provider/model policy; F3-393 owns the visible Settings selectors.
depends_on:
- MS-017
- MS-073
- MS-074
- GRS-049
unblocks: []
acceptance_criteria:
- Goals use the ordinary Assistant model resolver and expose no worker/verifier selectors.
- Legacy role-policy values are inert compatibility reads and cannot recreate retired Goal roles.
- Independent checking and implementation remain distinct work requests under MS-109.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future Goal Runtime model-role resolver review
risk_class: goal_runtime_model_resolution_drift
reasoning_tier: high
context_scope: goal_runtime_model_policy
implementation_surfaces:
  - Plans/Models_System.md
  - Plans/Goal_Runtime_System.md
  - Plans/Multi-Account.md
node_compile_hint:
  mode: goal_runtime_model_role_resolution
  create_worknodes: false
source_lineage:
  - pldg-20260616-001-goal-runtime-system:atom-0075
  - pldg-20260616-001-goal-runtime-system:atom-0076
  - pldg-20260616-001-goal-runtime-system:atom-0103
  - pldg-20260616-001-goal-runtime-system:atom-0104
  - pldg-20260616-001-goal-runtime-system:atom-0105
  - pldg-20260616-001-goal-runtime-system:dec-0018
  - pldg-20260616-001-goal-runtime-system:dec-0019
preserved_exact_tokens:
  - "worker_default"
  - "planner"
  - "evaluator"
  - "adjudicator"
  - "verifier"
  - "requested/effective model"
  - "capability evidence"
negative_constraints:
- Do not revive Goal model-role policy or certification tier semantics from compatibility data.
owner_hints:
  - Plans/Models_System.md
  - Plans/Goal_Runtime_System.md
  - Plans/Multi-Account.md
```

## Ledger Compile Addendum - pldg-20260616-002

### MS-109 - Orchestrator Capability Lane Binding Policy

```yaml
plan_unit_id: MS-109
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Model routing uses six jobs: Planning and supervising (overseer), Everyday building (worker), Easy,
  routine jobs (low_effort_worker), Design and layout (gui_frontend_worker), The hardest jobs
  (high_effort_worker), and Checking finished work (auditor). Resolve the configured model/depth through
  §2; a blank job follows Everyday model, except Easy, routine jobs follows Everyday building. Keep
  configured provider/account/model-profile identity, capability evidence and requested/effective
  receipts. Old low_cost_executor maps to low_effort_worker,
  standard_reviewer/verifier/adjudicator/certifier map to auditor, high_reasoning_orchestrator maps to
  overseer as compatibility input names only, without restoring retired Goal roles. Missing usable models
  after named inheritance return typed blocked states with recovery; never arbitrary defaults. Preserve
  per-piece build policies, parent ceilings and separate checking versus implementation selections.
  Helpers may use any parent-selected available model and effort; available means allowed and runnable
  under policy/parent ceilings, otherwise ordinary job/everyday defaults apply. Models owns no
  write_mode, lease or certification semantics.
gui_related: false
gui_classification_reason: Lane binding resolution is backend model/provider policy; FinalGUISpec owns visible Settings controls.
depends_on:
- MS-005
- MS-108
unblocks: []
acceptance_criteria:
- Six job routes resolve configured providers, accounts, model profiles and model/depth pairs.
- Easy, routine jobs inherits Everyday building when blank and handles only small, low-risk, non-GUI implementation.
- Legacy lane bindings are compatibility reads; ambiguous retired maps are disclosed and do not write new job
  defaults automatically.
- A required job with no usable model after inheritance blocks with recovery instead of choosing arbitrarily.
- Cheap implementation never acts as verifier, adjudicator or certifier; checking and implementation remain
  distinct requests.
- Parent-selected helper model and effort obey actual authority, availability and policy ceilings without a
  separate Settings row.
- Receipts preserve requested/effective identity and capability evidence.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - future capability-lane resolver review
risk_class: capability_lane_resolution_drift
reasoning_tier: high
context_scope: orchestrator_goal_model_policy
implementation_surfaces:
  - Plans/Models_System.md
  - Plans/FinalGUISpec.md
  - Plans/Multi-Account.md
  - Plans/Provider_OpenCode.md
  - Plans/Goal_Runtime_System.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
  - Plans/Permissions_System.md
  - Plans/WorktreeGitImprovement.md
node_compile_hint:
  mode: orchestrator_capability_lane_binding
  create_worknodes: false
source_lineage:
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0027
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0028
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0029
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0030
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0033
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0034
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0038
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0055
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0090
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0092
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0093
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0102
  - pldg-20260616-002-orchestrator-goal-runtime-flow:dec-0004
  - pldg-20260616-002-orchestrator-goal-runtime-flow:corr-0002
preserved_exact_tokens:
  - "capability_lane"
  - "agent_role"
  - "low_cost_executor"
  - "standard_reviewer"
  - "high_reasoning_orchestrator"
  - "verifier"
  - "adjudicator"
  - "certifier"
  - "requested/effective"
  - "unconfigured-lane"
  - "compatibility/search aliases"
  - "tier-era wording"
  - "write_mode"
  - "certification_tier"
negative_constraints:
- Do not hardcode provider/model defaults.
- Do not resolve low_cost_executor or low_effort_worker as verifier, adjudicator or certifier work.
- Do not revive tier-era or Goal certification roles.
- Do not make Models own write_mode enforcement, worktree leases or certification semantics.
owner_hints:
  - Plans/Models_System.md
  - Plans/FinalGUISpec.md
  - Plans/Multi-Account.md
  - Plans/Provider_OpenCode.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
  - Plans/Permissions_System.md
  - Plans/WorktreeGitImprovement.md
```

## Ledger Compile Addendum - pldg-20260617-001-plans-to-code-handoff

### MS-110 - Condensed Plans-To-Code Model Settings

```yaml
plan_unit_id: MS-110
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Models_System owns seven main user-facing model settings for plans-to-code automation: Default Model,
  Overseer Model, Worker Model, Low-Effort Worker Model, GUI / Frontend Worker Model, High-Effort Worker
  Model, and Auditor Model. Default Model covers assistant chat, normal Planning Wizard conversation,
  ordinary research/browser lookup, and fallback behavior. "Plan Wizard conversation" survives only as
  legacy source wording. Overseer Model covers Planning Wizard ledger-to-Plans conversion, PRD Builder
  structured conversion, Plans-to-WorkNode-request compilation,
  seam/split/merge decisions, execution supervision, graph patch recommendations, and blocked-state
  reasoning. Worker Model handles normal WorkNode implementation; GUI / Frontend Worker Model handles
  GUI/frontend/UX/layout/visual WorkNodes; High-Effort Worker Model handles difficult, broad, repo-wide,
  high-risk, or high-reasoning WorkNodes; Auditor Model owns the Auditor audit-to-repair loop,
  verification, certification, quality gates, and evidence review. The loop repeats audit, bounded
  repair, and re-audit, also recorded by the legacy source token audit/repair/audit, until completion is
  certified, a critical block or authority boundary stops the loop, or the review limit of
  Plans/Planning_Wizard.md#PWIZ-129 is reached.
  No Executor Model setting is exposed because Executor is deterministic scheduler/runtime machinery and Overseer
  handles execution-level reasoning around it. High-Effort Worker Model covers repo-wide reasoning
  explicitly, and Executor deterministic runtime behavior stays outside user-facing model settings. Low-
  Effort Worker Model is Easy, routine jobs: small, low-risk, non-design implementation only. A blank
  value inherits Worker Model with its effort and never performs checking. The PRD Builder, Planning
  Wizard, building and Scout start from the common defaults and permit run overrides; their screens are
  redesigned separately. Which tier each step of Scout uses belongs to
  Plans/Scout_Competitive_Analysis.md#SCA-021.

  Under Checking finished work (Auditor Model), the user can open the advanced Review roles list,
  collapsed by default.
  Only the five review roles named in PWIZ-129 and one stand-in for each have overrides here. These
  choices belong to that job and expose no internal subrole settings. Each override starts blank and
  shows the effective model and depth inherited from Checking finished work. When that job is blank,
  MS-109 resolves it through Everyday model. Clearing an override restores inheritance. Apply the
  stand-in and independence rules of PWIZ-129 to the resolved models.

  On a user's build, the review of each unit and each audit and re-audit of this loop is a review read under
  Plans/Planning_Wizard.md#PWIZ-129. That unit owns the limit on review rounds for each piece of work the user asked
  for, how reads are counted and shared, the lower-cost first read of small work, and the hold and the Overseer's
  diagnosis when the last round fails. The loop stops when that limit is reached, or sooner when the work is certified
  or blocked or a stricter rule applies, and it is never certified because its rounds ran out. The
  requirements-quality steps of the Auditor loop over the project pack keep the bounds Plans/Decision_Policy.md gives
  them.

  Routing a repair from failure evidence that has already been captured, by classifying it and assigning
  the next repair step, is not a review read and uses no round. That routing alone never certifies the
  work, overturns or closes a finding, or approves a repair. Any new assessment of the work or fresh
  opinion on its merits is a review read whatever it is called, including a high-end adjudication under
  Plans/Executor_Protocol.md#EP-102. It uses a remaining round and does not run once the rounds are spent.
  Hands-off root-cause repair, normal escalation and deterministic checks go on as EP-102 sets them.
gui_related: true
gui_classification_reason: This unit defines user-facing Settings labels and GUI/frontend model routing labels.
depends_on: [MS-109]
unblocks: [F3-396, EP-100, OP-023, GRS-028]
acceptance_criteria:
  - Everyday model and the six job rows remain the seven main model settings for this flow.
  - Plan Compiler, Planning Wizard ledger-to-Plans, and PRD Builder structured conversion map to Overseer Model.
  - Old fixed validation-pass model settings are replaced by Auditor Model and an Auditor audit-to-repair loop where this compile touches the concept.
  - Legacy `validation_pass_report` artifact family names and old Pass 1 / Pass 2 / Pass 3 names remain Project Output/Chain Wizard lineage or compatibility aliases only; they are not user-facing validation-pass model selectors or active process stages.
  - Executor remains deterministic runtime/scheduler machinery and does not gain an Executor Model setting.
  - Expanding Review roles under Checking finished work adds no job row. Distinct choices for each PWIZ-129 role and stand-in survive reload. Blank and cleared overrides show and follow the effective Checking finished work model and depth, including MS-109 inheritance from Everyday model.
  - "On a user's build, the units' reviews and the Auditor's audits and re-audits are review reads under PWIZ-129, which owns their limit. The loop stops at that limit, sooner when the work is certified or blocked, and running out of rounds never certifies the work."
  - "After the last round only the Overseer's diagnosis under PWIZ-129, one bounded repair and deterministic checks run. Nothing certifies the work, and work with a finding that matters still open is reported blocked under PWIZ-128 as PWIZ-129 sets."
  - "Classifying captured failure evidence and assigning the next repair step uses no round and cannot certify the work, overturn or close a finding, or approve a repair. A new assessment of the work, however it is titled, high-end adjudication included, uses a remaining round and does not run after the third."
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
  - future Settings model-role review
risk_class: model_role_drift
reasoning_tier: high
context_scope: plans_to_code_model_settings
implementation_surfaces: [Plans/Models_System.md, Plans/FinalGUISpec.md, Plans/Executor_Protocol.md, Plans/Goal_Runtime_System.md]
node_compile_hint: {mode: model_settings_contract, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0018
  - pldg-20260617-001-plans-to-code-handoff:atom-0019
  - pldg-20260617-001-plans-to-code-handoff:atom-0020
  - pldg-20260617-001-plans-to-code-handoff:atom-0021
  - pldg-20260617-001-plans-to-code-handoff:atom-0022
  - pldg-20260617-001-plans-to-code-handoff:atom-0023
  - pldg-20260617-001-plans-to-code-handoff:dec-0006
  - pldg-20260617-001-plans-to-code-handoff:dec-0007
  - pldg-20260617-001-plans-to-code-handoff:dec-0008
  - pldg-20260617-001-plans-to-code-handoff:corr-0001
  - pldg-20260617-001-plans-to-code-handoff:corr-0002
  - pldg-20260617-001-plans-to-code-handoff:corr-0003
  - Plans/Decision_Log.md#DL-2616
  - "pm-mail 1219233508-e0e9 (codex-worknode-synthesis, 2026-12-19, D874): the ordinary Auditor loop on a user's build follows the three-round limit"
  - "pm-mail 1219235253-d413 (codex-worknode-synthesis, 2026-12-19, D886): routing captured failure evidence uses no round; any new assessment, high-end adjudication included, uses a remaining round; transcribes Jared on 2026-12-16: \"It's 3 review rounds period.\" and \"We need to make a change to the way reviews work in T3 and all our projects.\""
  - "pm-mail 1220063031-091c (codex-worknode-synthesis, 2026-12-20, D1070) and T3 message D1071: the review limit of a user's build has one owner, Plans/Planning_Wizard.md#PWIZ-129, which this loop refers to"
preserved_exact_tokens:
  - "Default Model"
  - "Overseer Model"
  - "Worker Model"
  - "GUI / Frontend Worker Model"
  - "High-Effort Worker Model"
  - "Auditor Model"
  - "assistant chat"
  - "Plan Wizard conversation"
  - "research/browser lookup"
  - "ledger-to-Plans"
  - "PRD Builder"
  - "Plans-to-WorkNode"
  - "execution supervision"
  - "graph patch recommendations"
  - "repo-wide reasoning"
  - "Auditor audit-to-repair loop"
  - "audit/repair/audit"
  - "critical block"
  - "No Executor Model"
  - "Executor deterministic"
negative_constraints:
  - Do not expose a long list of internal subrole settings.
  - Do not create a separate user-facing Plan Compiler Model unless later added as advanced override.
  - Do not expose legacy Pass 1 / Pass 2 / Pass 3 Plan Wizard model settings or active stages; those names may survive only as legacy compatibility aliases.
  - Do not call the deterministic scheduler a model-backed Executor agent.
  - Do not certify work, close a finding or give a verdict because its review rounds ran out.
  - Do not run a fourth review round on a user's build or reset the count for a fix, a new version or a rebuild.
  - Do not let routing of failure evidence reassess the work, or run a high-end adjudication after the rounds are spent.
stale_retired_dispositions:
  - "Plan Wizard conversation is retained only as a legacy source token from the plans-to-code handoff cycle; current model-setting prose uses Planning Wizard."
owner_hints:
  - Plans/Models_System.md
  - Plans/FinalGUISpec.md
  - Plans/Executor_Protocol.md
  - Plans/Goal_Runtime_System.md
```

### MS-111 - Plans-To-Code Model Resolution Receipt

```yaml
plan_unit_id: MS-111
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Every dispatched WorkNode and every plans-to-code role resolution records a model resolution receipt
  with requested_lane, requested_model_profile, effective_model_profile, fallback_used, fallback_reason,
  and capability_checks. WorkNode requests carry work_type, gui_related, frontend_related, effort class,
  reasoning tier, context size, validation cost, risk class, authority risk, user-visible risk, and
  capability lane metadata so native routing can choose Worker Model, Low-Effort Worker Model, GUI /
  Frontend Worker Model, High-Effort Worker Model, Auditor Model, or Overseer Model without exposing
  Codex-only external GUI-agent CLI bridge settings in built Puppet Master. The receipt is the native
  provider/model routing proof for built Puppet Master and preserves effort_class and capability_lane in
  the canonical routing body. Route to low_effort_worker/low_effort_worker_model only when tags describe
  small, low-risk, non-GUI implementation; review/validation and difficult work cannot use that shortcut.
  Record named inheritance and requested/effective effort.
gui_related: false
gui_classification_reason: This unit defines backend model-resolution receipts and routing metadata; visible labels are consumed by FinalGUISpec.
depends_on: [MS-110]
unblocks: [EP-100, PNC-013, RAP-029, CV-289]
acceptance_criteria:
  - WorkNode dispatch and plans-to-code roles emit requested/effective model profile, fallback, and capability check evidence.
  - GUI/frontend and high-effort routing use native model lanes in built Puppet Master.
  - Codex bootstrap external GUI-agent CLI request artifacts remain bootstrap-only and are not exposed as built product Settings.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
risk_class: model_resolution_opacity
reasoning_tier: high
context_scope: worknode_model_resolution
implementation_surfaces: [Plans/Models_System.md, Plans/plans_to_code_handoff.schema.json, Plans/Executor_Protocol.md, Plans/Runtime_Artifacts_Panel.md]
node_compile_hint: {mode: model_resolution_receipt_contract, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0012
  - pldg-20260617-001-plans-to-code-handoff:atom-0017
  - pldg-20260617-001-plans-to-code-handoff:atom-0024
  - pldg-20260617-001-plans-to-code-handoff:dec-0009
  - pldg-20260617-001-plans-to-code-handoff:dec-0010
  - pldg-20260617-001-plans-to-code-handoff:corr-0004
preserved_exact_tokens:
  - "GUI / Frontend Worker Model"
  - "native provider/model routing"
  - "requested_model_profile"
  - "effective_model_profile"
  - "fallback_used"
  - "capability_checks"
  - "capability_lane"
negative_constraints:
  - No Antigravity/Claude Code/Cursor/OpenCode CLI bridge setting in built Puppet Master.
owner_hints:
  - Plans/Models_System.md
  - Plans/Executor_Protocol.md
  - Plans/Runtime_Artifacts_Panel.md
```

ContractRef: ContractName:Plans/Models_System.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Executor_Protocol.md


## Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260618-001-prd-planning-wizard` into this existing owner or consumer doc. It does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### MS-112 - Planning Product Role Routing Consumers

```yaml
plan_unit_id: MS-112
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: 'Use Overseer for ledger-to-PRD, ledger-to-topic-plan, cross-topic integration, and compilation supervision; Auditor for audit, repair verification, and certification; High-Effort Worker for bounded difficult or repository-wide analysis; controller remains sole canonical writer.'
gui_related: false
gui_classification_reason: Backend, planning, contract, governance, or workflow behavior rather than visual presentation.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "The controller remains the sole canonical writer, and a read-only subagent does not mutate canonical ledgers, PRDs, Plans, WorkGraphs or runtime records."
- "Overseer handles ledger-to-PRD, ledger-to-topic-plan, cross-topic integration and compilation supervision, while Auditor handles audit, repair verification and certification."
- "Bounded difficult or repository-wide analysis routes to the High-Effort Worker."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: owner_drift
reasoning_tier: standard
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Models_System.md
- Plans/Personas.md
- Plans/PRD_Builder.md
- Plans/Planning_Wizard.md
- Plans/Plan_To_Node_Compilation.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0015
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/03-planning-wizard.md#SRC-PLANNING
source_atom_ids:
- atom-0015
decision_refs:
- dec-0005
correction_refs: []
preserved_exact_tokens:
- Overseer
- Auditor
- High-Effort Worker
- sole canonical writer
negative_constraints:
- Do not let read-only subagents mutate canonical ledgers, PRDs, Plans, WorkGraphs, or runtime records.
owner_hints:
- Plans/Personas.md
- Plans/Models_System.md
- Plans/PRD_Builder.md
- Plans/Planning_Wizard.md
- Plans/Plan_To_Node_Compilation.md
```


## Ledger Compile Addendum - pldg-20260626-001-feature-name

This addendum compiles accepted source-lineage obligations from bootstrap ledger `pldg-20260626-001-feature-name` into this existing owner/consumer doc. It creates canonical PlanUnits only; it does not create WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, generated governance artifacts, or production build tasks.

### MS-116 - Vision Bridge Requested Effective Route Resolution

```yaml
plan_unit_id: MS-116
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Vision bridge route resolution selects an eligible vision-capable provider/model/account from PM
  capability records and project/account policy. PM shows requested/effective provider, model, and account; records
  usage/cost refs when available; retries only bounded transient failures; and falls back to another eligible route
  only when policy permits and disclosure permission covers the destination. Catalog visibility or HTTP availability
  alone is not proof that a route currently supports image input.
gui_related: true
gui_classification_reason: Requested/effective provider/model/account states are user-visible model-route disclosure
  for image understanding.
depends_on:
- PS-121
unblocks:
- T-165
- RAP-035
acceptance_criteria:
- Live PlanUnit exists in the adjudicated owner doc with reciprocal ledger source_lineage.
- Exact source tokens, negative constraints, owner hints, and user corrections are preserved in PlanUnit metadata.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks
  are created by this compile.
- "Vision bridge route resolution selects an eligible vision-capable provider/model/account from the PM capability records and the project/account policy."
- "The bridge falls back to another eligible route only when policy permits and the disclosure permission covers the destination, and it never silently reroutes an image to a provider/account the user did not allow."
- "PM shows the requested/effective provider, model and account for the bridge route and records usage/cost refs when available."
- "Catalog visibility or HTTP availability alone is not proof that a route currently supports image input."
- "A vision bridge attempt is retried only for a bounded transient failure, so a failure that is not transient gets no retry and a transient one stops at the attempt bound; the attempt count has provenance: gap; gap_note: MS-116 states a bound without naming an attempt count."
validation_surfaces:
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260626-001-feature-name
- python3 scripts/pm-plan-index.py validate
- git diff --check
risk_class: vision_model_route_drift
reasoning_tier: high
context_scope: vision_bridge_model_resolution
implementation_surfaces:
- Plans/Models_System.md
- future model route resolver
node_compile_hint:
  mode: vision_bridge_model_resolution
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260626-001-feature-name:atom-0074
- pldg-20260626-001-feature-name:atom-0087
- Plans/Media_Generation_and_Capabilities.md
- Plans/Provider_OpenCode.md
- chat:vision-bridge-defaults-answer
- external:github.com/alfaoz/opencode-see-image@cde1615f6dfc9039c58da6813112ee53391b5b49
- chat:vision-pressure-test-request
- chat:vision-pressure-test-defaults-answer
- Plans/Models_System.md
source_atom_ids:
- atom-0074
- atom-0087
decision_refs:
- dec-0014
- dec-0015
- dec-0016
- dec-0017
preserved_exact_tokens:
- provider/model capability matrix
- project/account policy
- media_input
- image input
- support-state
- opencode-go
- mimo-v2.5-free
- 2. yes
- requested/effective provider/model/account
- usage/cost refs
- bounded transient failures
- falls back
- policy permits
- disclosure permission covers the destination
- 'yes'
negative_constraints:
- Do not hardcode OpenCode `opencode-go` or `mimo-v2.5-free` as PM's bridge defaults.
- Do not flatten route-specific media state into a single provider-level boolean.
- Do not clear a route as vision-capable without current provider/model capability evidence.
- Do not depend on OpenCode `auth.json`, OpenCode DB, Bun, or OpenCode CLI dependency for PM bridge routing.
- Do not silently reroute an image to a different provider/account than the user allowed.
- Do not treat provider catalog visibility as proof that a route can currently process image input.
- Do not hide usage/cost attribution when the bridge uses a separate model route.
owner_hints:
- Plans/Models_System.md
- Plans/Media_Generation_and_Capabilities.md
- Plans/Provider_OpenCode.md
- Plans/usage-feature.md
- Plans/Contracts_V0.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/Permissions_System.md
```

### MS-117 - Teach Teacher Low End Model Setting

```yaml
plan_unit_id: MS-117
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Teach/Teacher defaults to a low-end/fast model and exposes a GUI-adjustable scoped model setting.
  Teacher threads disclose requested and effective model, fallback/clamp state, setting source, and
  whether a stronger model is recommended for handoff. Setting states cover default, user override,
  unavailable route, capability clamp, policy denial, inherited project/account default, and temporary
  fallback; Teach model defaults are explained in Help/Glossary content. The unset/fast policy resolves
  the smallest allowed runnable model each time, never a hard-coded vendor model. If no small model is
  available, Teach remains available through the permitted normal fallback, shows its effective model and
  why before provider dispatch, and never silently selects an unrequested costly/high-effort route.
  Preserve policy denial and all existing disclosure/permission gates. The model/depth selection lives in
  the one Defaults list, not the Teacher Persona.
gui_related: true
gui_classification_reason: Defines visible settings, model chips, fallback states, and requested/effective model
  disclosure for Teach/Teacher.
depends_on:
- P-055
unblocks:
- ATS-014
acceptance_criteria:
- Live PlanUnit exists in the adjudicated owner doc with reciprocal ledger source_lineage.
- Exact source tokens, negative constraints, owner hints, and user corrections are preserved in PlanUnit metadata.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks
  are created by this compile.
- "The unset/fast Teach policy resolves the smallest allowed runnable model each time, never a hard-coded vendor model."
- "Teacher threads disclose the requested and effective model, the fallback/clamp state, the setting source and whether a stronger model is recommended for handoff."
- "The Teach setting states cover default, user override, unavailable route, capability clamp, policy denial, inherited project/account default and temporary fallback."
- "If no small model is available, Teach stays available through the permitted normal fallback and shows its effective model and why before provider dispatch, never silently selecting an unrequested costly/high-effort route."
validation_surfaces:
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260626-001-feature-name
- python3 scripts/pm-plan-index.py validate
- git diff --check
risk_class: teach_model_setting_drift
reasoning_tier: standard
context_scope: teach_teacher_model_setting
implementation_surfaces:
- Plans/Models_System.md
- future Teach settings row
- future Teacher thread model chips
node_compile_hint:
  mode: teach_teacher_model_setting
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260626-001-feature-name:atom-0091
- pldg-20260626-001-feature-name:atom-0092
- pldg-20260626-001-feature-name:atom-0100
- pldg-20260626-001-feature-name:atom-0108
- pldg-20260626-001-feature-name:atom-0127
- pldg-20260626-001-feature-name:atom-0136
- pldg-20260626-001-feature-name:atom-0141
- chat:teacher-feature-initial-framing
- Plans/Models_System.md#PERSONA-MODEL-OVERRIDES
- Plans/Models_System.md#7.2-Settings--Models
- Plans/assistant-chat-design.md#1.1-Chat-controls-platform-model-and-reasoningeffort
- Plans/Models_System.md#2
- Plans/Models_System.md#5-Per-Persona-runtime-preferences
- chat:teach-visual-specificity-challenge
- chat:teach-gap-fill-correction
- q-0028
- chat:teach-bundle-accepted-pmconcept-reference
- chat:work-through-teach-gaps
- Plans/FinalGUISpec.md#19.5-runtime-display-requirements
- Plans/FinalGUISpec.md#19.7-provider-gap-disclosure-rule
source_atom_ids:
- atom-0091
- atom-0092
- atom-0100
- atom-0108
- atom-0127
- atom-0136
- atom-0141
decision_refs:
- dec-0018
- dec-0019
- dec-0020
- dec-0021
- dec-0022
- dec-0023
- dec-0024
correction_refs:
- corr-0002
- corr-0003
preserved_exact_tokens:
- default to a low end model
- low end model
- fast
- Smallest/cheapest available model
- setting too in the gui to adjust the model
- Settings > Models
- current defaults and their source
- model precedence chain
- default_model
- default_variant
- requested/effective
- fallback
- warning
- Auto/fast default
- selected override
- Reset to Auto
- Teacher persona
- low-end model
- low-end/fast model
- requested model
- effective model
- provider availability
- fallback reason
- Teacher persona details
- setting too in the gui
- Teacher mode header
- requested/effective Persona
- current surface/context chip
- Teach capture availability
- Start guided walkthrough
- Show sources
- Save as taught memory
- Hand off
negative_constraints:
- Do not silently default Teach/Teacher to a high-cost or high-effort model when the user has not asked for it.
- Do not hardcode one provider-specific low-end model as universal PM canon.
- Do not block Teach if the preferred low-end model is unavailable; follow Models_System fallback and disclosure
  rules.
- Do not hide the Teach/Teacher model default in an uneditable shipped Persona file only.
- Do not let the GUI setting imply a model is applied when provider capability filtering skipped or fell back from
  it.
- Do not duplicate generic Chat model picker behavior without clarifying Teach/Teacher default scope.
- Do not make Teach/Teacher model settings ambiguous about scope or precedence.
- Do not show unavailable low-end preferences as applied when runtime fallback selected something else.
- Do not turn Teach into an eighth broad automation setting; its scoped Defaults-list row is sufficient.
- Do not make Teach model configuration invisible in a raw PERSONA.md file only.
- Do not create a broad new automation model class when a scoped Teach/Teacher row is sufficient.
- Do not show fallback model choice as if the requested low-end setting was applied.
- Do not hide fallback from requested model to effective model.
- Do not make Teach model configuration raw-file only.
- Do not reuse a broad automation model setting when a scoped Teach/Teacher setting is intended.
- Do not hide requested/effective model differences.
- Do not let Settings imply a provider honored a Teacher model preference when it was skipped or clamped.
- Do not create a broad eighth automation model setting for Teach.
- Do not invent a separate chat product surface for Teacher.
- Do not hide requested/effective Persona/model state.
- Do not show Save as taught memory unless the content is eligible and user confirmation is still required.
owner_hints:
- Plans/Models_System.md
- Plans/Personas.md
- Plans/Prompt_Pipeline.md
- Plans/FinalGUISpec.md
- Plans/assistant-chat-design.md
```

## Ledger Compile Addendum - pldg-20260629-001-feature-name

This addendum compiles the Free Models ledger into Models_System ownership. It preserves the ledger as source lineage only, keeps Provider_OpenCode adjacent/reference-only, and does not create WorkNodes, NodeSeeds, executable queues, generated governance artifacts, or implementation files.

### MS-118 - Free Models Wrapper Catalog And Route Readiness Identity

```yaml
plan_unit_id: MS-118
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: 'PM exposes a single direct-provider grouping named `Free Models` for supported active free/free-limited
  upstream entries, while preserving the underlying provider, model, account/profile, auth surface, billing/entitlement,
  transport, quota, and source identity. The wrapper must not rewrite canonical stored provider/model ids into `free_models/*`;
  it must retain `provider_entry_id`, `provider_family_id`, `model_provider_id`, canonical provider/model ids, stable
  PM imported ids, hidden subprovider/auth/quota metadata, source refs, and alias/rename/provider-move mappings. Catalog
  presence or freshness does not prove `usable_now`, quota health, routing readiness, capability support, or policy eligibility.
  DL-259, Jared 2026-10-31: D5 A: the live Free Models source is github.com/vava-nessa/free-coding-models v0.6.0, read
  2026-10-31; the June v0.5.39 inspection remains historical lineage. Onboarding and Settings show OpenRouter free models
  (sign-in), Groq free plan (key) and NVIDIA free models (key) up front. Other currently eligible free providers from
  the same Free Models catalog appear behind one closed-by-default advanced control in each surface. That list is catalog-driven,
  never a pinned list or count, and still applies the Models owner’s supported/free/readiness filters. GitHub Models
  retired on 2026-07-30 and has no active setup/catalog/routing action; saved choices remain No longer available and
  never become Copilot. Cerebras, Hugging Face and Ollama Cloud are excluded from the free offer. Authentication, billing
  class and currently usable account/model identity remain separate; catalog labels do not prove a route is free. No
  changing limits or prices are frozen in onboarding prose.'
gui_related: true
gui_classification_reason: Defines the user-visible `Free Models` provider grouping, catalog rows, badges, and model-selector eligibility states.
depends_on: []
unblocks: []
acceptance_criteria:
- '`Free Models` appears as one PM direct-provider grouping while underlying provider/model/account/source identity remains
  traceable.'
- Every active supported free/free-limited entry can be listed with badges, but unsupported upstream additions are hidden
  from normal catalog/detail/search/top-10/setup/routing surfaces.
- Saved top-10 or section-specific choices that disappear or become ineligible remain saved as `No longer available`,
  are skipped automatically, and are not silently deleted or replaced.
- Catalog freshness is represented separately from `usable_now`, quota health, routing readiness, and capability support.
- 'DL-259, Jared 2026-10-31: D5 A: the live Free Models source is github.com/vava-nessa/free-coding-models v0.6.0, read
  2026-10-31; the June v0.5.39 inspection remains historical lineage. Onboarding and Settings show OpenRouter free models
  (sign-in), Groq free plan (key) and NVIDIA free models (key) up front. Other currently eligible free providers from
  the same Free Models catalog appear behind one closed-by-default advanced control in each surface. That list is catalog-driven,
  never a pinned list or count, and still applies the Models owner’s supported/free/readiness filters. GitHub Models
  retired on 2026-07-30 and has no active setup/catalog/routing action; saved choices remain No longer available and
  never become Copilot. Cerebras, Hugging Face and Ollama Cloud are excluded from the free offer. Authentication, billing
  class and currently usable account/model identity remain separate; catalog labels do not prove a route is free. No
  changing limits or prices are frozen in onboarding prose.'
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Free Models catalog identity and alias/rename fixture coverage
  - Free Models catalog-vs-usable routing readiness fixtures
risk_class: provider_identity_drift
reasoning_tier: high
context_scope: free_models_catalog_identity
implementation_surfaces:
  - Plans/Models_System.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
  - Plans/FinalGUISpec.md
  - Plans/Multi-Account.md
node_compile_hint:
  mode: free_models_catalog_identity_planunit
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/ledgers/v2/pldg-20260629-001-feature-name/records/design_atoms.jsonl
  - Plans/ledgers/v2/pldg-20260629-001-feature-name/source_shards/free_coding_models_upstream_inspection_20260629.json
  - Plans/ledgers/v2/pldg-20260629-001-feature-name/source_shards/free_coding_models_temp_checkout_inspection_20260629.json
  - https://github.com/vava-nessa/free-coding-models
source_atom_ids: [atom-0007, atom-0008, atom-0009, atom-0013, atom-0015, atom-0016, atom-0027, atom-0068, atom-0069, atom-0072, atom-0073, atom-0075, atom-0079, atom-0092, atom-0096, atom-0123, atom-0127, atom-0130, atom-0134, atom-0138, atom-0139, atom-0142, atom-0143, atom-0185, atom-0189, atom-0194, atom-0198, atom-0275, atom-0276, atom-0279, atom-0280, atom-0291, atom-0292, atom-0293, atom-0294]
preserved_exact_tokens:
  - "Free Models"
  - "every active free/free-limited with badges"
  - "provider_entry_id"
  - "provider_family_id"
  - "model_provider_id"
  - "No longer available"
  - "unsupported"
  - "If they arent supported, they just should show up at all."
  - "usable_now"
negative_constraints:
  - Do not rewrite canonical provider_id/model_id identifiers into `free_models/*`.
  - Do not treat catalog refresh as proof of `usable_now`, quota health, routing readiness, or capability support.
  - Do not show unsupported upstream additions in normal Free Models catalog, detail, search, top-10, routing, or setup surfaces.
  - Do not silently delete saved top-10 or section-specific model choices when upstream removes or invalidates them.
owner_hints:
  - Plans/Models_System.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
  - Plans/FinalGUISpec.md
```

### MS-119 - Free Models Auto Apply Source Resolver And Runtime Adapter Boundary

```yaml
plan_unit_id: MS-119
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: 'Free Models Auto Apply tracks the configured upstream source/channel for `vava-nessa/free-coding-models`,
  imports trusted catalog/settings/runtime-behavior material through PM-owned schemas, and applies validated Free Models
  changes automatically on checks. PM checks on app launch plus daily background by default, with configurable cadence,
  but launch checks run after startup in the background and keep last known-good active until validation completes. Runtime
  behavior changes are automatic only for the Free Models provider and must enter PM through PM-owned declarative router,
  probe, normalizer, fallback, source-resolver, test, activation, quarantine, and rollback records. DL-259, Jared 2026-10-31:
  D5 A: the live Free Models source is github.com/vava-nessa/free-coding-models v0.6.0, read 2026-10-31; the June v0.5.39
  inspection remains historical lineage. Onboarding and Settings show OpenRouter free models (sign-in), Groq free plan
  (key) and NVIDIA free models (key) up front. Other currently eligible free providers from the same Free Models catalog
  appear behind one closed-by-default advanced control in each surface. That list is catalog-driven, never a pinned list
  or count, and still applies the Models owner’s supported/free/readiness filters. GitHub Models retired on 2026-07-30
  and has no active setup/catalog/routing action; saved choices remain No longer available and never become Copilot.
  Cerebras, Hugging Face and Ollama Cloud are excluded from the free offer. Authentication, billing class and currently
  usable account/model identity remain separate; catalog labels do not prove a route is free. No changing limits or prices
  are frozen in onboarding prose.'
gui_related: true
gui_classification_reason: Includes model-settings cadence controls and user-visible refresh/update status hooks.
depends_on: []
unblocks: []
acceptance_criteria:
- Auto Apply accepts only configured trusted source/channel material with source refs, hashes, schema ids, import disposition,
  and activation/quarantine/rollback receipts.
- App launch checks never block PM startup or active work for routine checks.
- Manual all-provider model refresh triggers the Free Models Auto Apply check only for Free Models; non-Free-Models providers
  remain catalog/model-refresh-only.
- Runtime behavior adaptation is PM-owned and Free-Models-scoped; upstream commands, local proxies, telemetry hooks,
  credential writers, endpoint installers, self-update logic, and arbitrary config writers are rejected.
- 'DL-259, Jared 2026-10-31: D5 A: the live Free Models source is github.com/vava-nessa/free-coding-models v0.6.0, read
  2026-10-31; the June v0.5.39 inspection remains historical lineage. Onboarding and Settings show OpenRouter free models
  (sign-in), Groq free plan (key) and NVIDIA free models (key) up front. Other currently eligible free providers from
  the same Free Models catalog appear behind one closed-by-default advanced control in each surface. That list is catalog-driven,
  never a pinned list or count, and still applies the Models owner’s supported/free/readiness filters. GitHub Models
  retired on 2026-07-30 and has no active setup/catalog/routing action; saved choices remain No longer available and
  never become Copilot. Cerebras, Hugging Face and Ollama Cloud are excluded from the free offer. Authentication, billing
  class and currently usable account/model identity remain separate; catalog labels do not prove a route is free. No
  changing limits or prices are frozen in onboarding prose.'
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Free Models source resolver and hash mismatch quarantine fixtures
  - Free Models runtime adapter schema and rollback fixtures
risk_class: upstream_runtime_adaptation_drift
reasoning_tier: high
context_scope: free_models_auto_apply
implementation_surfaces:
  - Plans/Models_System.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
  - Plans/Permissions_System.md
  - Plans/FileSafe.md
  - Plans/Runtime_Artifacts_Panel.md
node_compile_hint:
  mode: free_models_auto_apply_source_resolver_planunit
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/ledgers/v2/pldg-20260629-001-feature-name/records/design_atoms.jsonl
  - Plans/ledgers/v2/pldg-20260629-001-feature-name/source_shards/free_coding_models_upstream_inspection_20260629.json
  - Plans/ledgers/v2/pldg-20260629-001-feature-name/source_shards/free_coding_models_temp_checkout_inspection_20260629.json
  - source-lineage snapshot observed tag v0.5.39 and commit 874842d49010591cd28200af9e68c8b365843c67 on 2026-06-29
source_atom_ids: [atom-0010, atom-0011, atom-0012, atom-0017, atom-0018, atom-0019, atom-0020, atom-0025, atom-0026, atom-0028, atom-0033, atom-0034, atom-0051, atom-0052, atom-0053, atom-0055, atom-0056, atom-0057, atom-0058, atom-0059, atom-0060, atom-0061, atom-0063, atom-0064, atom-0066, atom-0067, atom-0070, atom-0071, atom-0076, atom-0080, atom-0131, atom-0135, atom-0193, atom-0195, atom-0196, atom-0197, atom-0199, atom-0200, atom-0201, atom-0203, atom-0204, atom-0205, atom-0207, atom-0208, atom-0277, atom-0278, atom-0287, atom-0288, atom-0289, atom-0290, atom-0295, atom-0296]
preserved_exact_tokens:
  - "Auto Apply"
  - "app launch plus a daily background check by default, then be configurable"
  - "inluding direct and cli(not just free)"
  - "Runtime behavior changes should be automatic too, but only for the free model provider."
  - "As long as it adapts to the PM structure."
  - "there is no staging"
  - "no, just update"
  - "native"
negative_constraints:
  - Do not run Free Models through Docker as the PM feature implementation.
  - Do not inherit the upstream local daemon as PM's execution model without PM-native adaptation.
  - Do not execute arbitrary upstream commands/scripts, local proxies, telemetry hooks, credential writers, endpoint installers, self-update logic, or arbitrary config writers.
  - Do not auto-apply upstream runtime behavior changes for non-Free-Models direct providers or CLI-backed providers.
  - Do not block PM startup or active work for routine launch Auto Apply checks.
owner_hints:
  - Plans/Models_System.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
  - Plans/Permissions_System.md
  - Plans/FileSafe.md
```

### MS-120 - Free Models Top-10 Precedence And Deterministic Fallback Eligibility

```yaml
plan_unit_id: MS-120
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: 'The Free Models priority setting is a PM-wide top-10 provider/model list across all providers and models.
  The default setup stays global and paid-first: paid providers/models are preferred over Free Models unless the user
  ranks Free Models above them. Section, surface, and role-specific PM model settings override the global top-10 and
  must disclose requested/effective behavior. Outside-top-10 fallback is deterministic by eligibility, policy, setup,
  cost, pressure, provider availability, and saved user ordering; it must not use recommendation, quality-rank, coding-strength,
  online-review, local-learning, or benchmark/probe-calibration language in this version. DL-259, Jared 2026-10-31: D4:
  confirm provider admission and executable conformance immediately before building Puppet Master. The wizard lists its
  provider choices without unconfirmed/not-verified badges, warnings or caveats. This scheduling decision does not change
  per-account authentication, entitlement, health or quota truth: Ready is the shared account owner’s current usable
  result, not merely signed in. DL-259 D4, Jared 2026-10-31: immediately before PM is built, confirm Z.AI’s listed-tools
  rule, Kimi Code’s client/session identity, OpenCode Go’s client/session identity and Muse’s Muse-only subscription
  credential. This is the pre-build provider-conformance checklist, not a wizard warning, badge or disabled choice.
  DL-2602, Jared 2026-11-24 (C-FIX79), applied 2026-11-25: the Free Models top-10 is not a second list. Puppet Master
  keeps one model defaults list, Settings > Models Default models (section 7.2), whose job rows are the
  model_defaults.list_setting_ids settings in Plans/settings_inventory.json at the This project and Everywhere layers.
  Each row saves one model selection (type model_picker) through the Settings transaction (cmd.settings.transaction.preview
  / cmd.settings.transaction.apply). A Free Models entry is used for a job only when the person picks it on that job
  row, either in the row picker or with the Free Models screen per-model action Use for a job, which writes the same
  row through the same transaction. No ranked top-10 store exists, and the ranked top-10 editor is retired. The top-10
  wording in this unit and in other passages reads as follows. The global top-10 is the Everywhere rows. Section, surface
  and role settings are the per-job rows and the section 2 rungs above them, and they keep requested/effective disclosure.
  Paid-first means the declared factory defaults are paid models and no Free Models entry replaces a row unless the person
  picks it there; that pick is how a user configures Free Models above paid ones. Saved top-10 order or list means the
  saved rows, which Auto Apply, provider setup refresh and catalog changes never insert into or change. Outside-top-10
  fallback means the section 2 resolution order with MS-118 No longer available handling and the Additive Correction v4
  no-silent-fallback rule, not a ranked fallback list.'
gui_related: true
gui_classification_reason: Governs the user-visible top-10 list, section override disclosure, selector behavior, and fallback labels.
depends_on: []
unblocks: []
acceptance_criteria:
- The top-10 list spans all providers/models, not just Free Models.
- Paid-first is the default initialization, but explicit user ordering can place Free Models above paid providers/models.
- 'DL-2602 (applied 2026-11-25): no ranked top-10 store or editor exists. A Free Models entry reaches a job only through
  that job row of the Settings > Models Default models list (one model_defaults.list_setting_ids setting per row, one
  model selection each), saved by cmd.settings.transaction.preview / cmd.settings.transaction.apply, whether picked in
  Settings or with the Free Models screen action Use for a job.'
- Section/surface/role overrides remain authoritative over the global top-10 and show requested/effective state in the
  GUI.
- New Ready Free Models entries may become deterministic outside-top-10 fallback candidates immediately, but never insert
  into or reorder saved top-10 entries without explicit user action.
- Current scope contains no recommended models, coding-strength scoring, online review lookup, local recommendation learning,
  or in-PM benchmark/probe calibration.
- 'DL-259, Jared 2026-10-31: D4: confirm provider admission and executable conformance immediately before building Puppet
  Master. The wizard lists its provider choices without unconfirmed/not-verified badges, warnings or caveats. This scheduling
  decision does not change per-account authentication, entitlement, health or quota truth: Ready is the shared account
  owner’s current usable result, not merely signed in.'
- 'DL-259 D4, Jared 2026-10-31: immediately before PM is built, confirm Z.AI’s listed-tools rule, Kimi Code’s client/session
  identity, OpenCode Go’s client/session identity and Muse’s Muse-only subscription credential. This is the pre-build
  provider-conformance checklist, not a wizard warning, badge or disabled choice.'
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Free Models top-10 precedence fixtures
  - Section override requested/effective model disclosure fixtures
risk_class: model_precedence_drift
reasoning_tier: high
context_scope: free_models_priority_and_fallback
implementation_surfaces:
  - Plans/Models_System.md
  - Plans/FinalGUISpec.md
  - Plans/Multi-Account.md
  - Plans/usage-feature.md
  - Plans/Prompt_Pipeline.md
node_compile_hint:
  mode: free_models_priority_precedence_planunit
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Plans/ledgers/v2/pldg-20260629-001-feature-name/records/design_atoms.jsonl
source_atom_ids: [atom-0022, atom-0023, atom-0029, atom-0035, atom-0036, atom-0037, atom-0038, atom-0039, atom-0040, atom-0041, atom-0074, atom-0078, atom-0094, atom-0098, atom-0099, atom-0100, atom-0102, atom-0103, atom-0104, atom-0105, atom-0109, atom-0113, atom-0117, atom-0118, atom-0122, atom-0124, atom-0126, atom-0128, atom-0150, atom-0152, atom-0154, atom-0155, atom-0156, atom-0158, atom-0159, atom-0160, atom-0164, atom-0168, atom-0171, atom-0172, atom-0175, atom-0176, atom-0202, atom-0206, atom-0235, atom-0239, atom-0243, atom-0247, atom-0281, atom-0282]
preserved_exact_tokens:
  - "top 10"
  - "across all the providers/models"
  - "Default to globally"
  - "paid providers should be preferred over the free models unless the user configured the free models above the paid ones in the top 10 list"
  - "those configurable settings override the top 10 and the gui should state that"
  - "No to all, don’t do recommended models."
  - "coding strength"
  - "benchmark"
negative_constraints:
  - Do not silently insert newly imported Ready Free Models entries into the user's saved top-10 list.
  - Do not silently reorder the user's saved top-10 list when Auto Apply imports validated Free Models entries.
  - Do not include recommended models, `Recommended for this section`, recommendation sorting/highlighting, recommendation confidence labels, local recommendation learning, online review lookup, or benchmark/probe calibration in the current Free Models version.
  - Do not hide requested/effective model differences when section settings override the global top-10.
owner_hints:
  - Plans/Models_System.md
  - Plans/FinalGUISpec.md
  - Plans/Multi-Account.md
  - Plans/usage-feature.md
```

## Ledger Compile Addendum - pldg-20260701-001-feature-intake

This addendum compiles first-run provider and Free Models sequencing from bootstrap ledger `pldg-20260701-001-feature-intake` into Models_System ownership. It does not create WorkNodes, NodeSeeds, executable queues, implementation files, runtime dispatch, generated governance artifacts, or a governance seal.

### MS-122 - First-Run Paid Provider And Free Models Sequencing

```yaml
plan_unit_id: MS-122
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  After an actual Project owner commit, or after explicit Set up a project later commits an authorized application/Computer
  setup under N15/MACS-006, first-run onboarding initializes provider/model setup with a paid-provider-first posture.
  Detected usable accounts and copied routes are verified and become Ready automatically without a Connect or
  Use This Provider gate. Authentication alone does not prove entitlement, billing, trust, capability, route,
  quota or readiness. Free Models and the retained exact token Fee models appear after that paid-provider prompt,
  including after explicit Skip, as an optional Set Up Free Models continuation inside Onboarding. MS-118..121
  retain canonical provider/model/account identity, exact underlying setup returns, paid-first default ordering,
  explicit user overrides, truthful eligibility and no recommendation/quality-ranking scope.


  DL-272 READY-NO-AI, 2026-11-01: With neither a usable AI account nor a usable Free Models route, Ready is titled
  Almost ready and offers the existing later setup path; it does not imply that planning is available. A usable
  free route counts as AI.


  DL-272 FO-18, 2026-11-01: When neither an AI account nor a Free Models route is usable, the Almost ready state
  has no celebration in any family or Light/Dark variant: no confetti, crew cheer, wink, bow or celebratory sound.
  Apply this eligibility check before any family-specific Ready moment. Skipping both AI routes is not success
  and does not make planning available; a usable free route still counts as AI. The Later path performs paid-first
  AI setup then lands in a real No project chat on its named Computer; no fake Project, unbound Planning Wizard
  landing or silent local claim. Protected sign-in stays human-only, installation explicit and every copied/detected
  account is rechecked on the actual work Computer. Almost ready/no-celebration and Free Models ordering remain
  unchanged.
gui_related: true
gui_classification_reason: Governs user-visible first-run provider/model sequencing, Free Models placement, top-10
  copy, and readiness labels.
depends_on:
- MS-120
- MS-121
- MA-040
- MA-064
- F3-409
unblocks:
- F3-411
- MA-066
- ATS-020
acceptance_criteria:
- Paid-provider setup is prompted before Free Models in first-run onboarding.
- Friendly `Connected` copy is not treated as proof that the provider is fully Ready unless owner readiness contracts
  prove it.
- Free Models top-10 and fallback behavior continues to preserve paid-first defaults and explicit user ordering.
- Free Models setup labels and availability reasons map through MS-121 and underlying provider/account state.
- Recommendation, quality-rank, coding-strength, online-review, local-learning, and benchmark/probe-calibration language
  remains absent from this first-run flow.
- Both provider_setup and free_models_setup require the actual committed Project context; copied routes or cached credentials
  never substitute for current owner readiness.
- Skipping the paid-provider prompt still offers optional Set Up Free Models; no second credential model or retired cmd.onboarding.free_models
  command is created.
- 'DL-272 READY-NO-AI, 2026-11-01: With neither a usable AI account nor a usable Free Models route, Ready is titled Almost
  ready and offers the existing later setup path; it does not imply that planning is available. A usable free route counts
  as AI.'
- 'DL-272 FO-18, 2026-11-01: When neither an AI account nor a Free Models route is usable, the Almost ready state
  has no celebration in any family or Light/Dark variant: no confetti, crew cheer, wink, bow or celebratory sound.
  Apply this eligibility check before any family-specific Ready moment. Skipping both AI routes is not success and
  does not make planning available; a usable free route still counts as AI.'
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- future first-run provider sequencing fixtures
- future Free Models paid-first/top-10 copy fixtures
risk_class: provider_readiness_false_ready
reasoning_tier: high
context_scope: first_run_provider_model_setup
implementation_surfaces:
- Plans/Models_System.md
- Plans/FinalGUISpec.md
- Plans/Multi-Account.md
- Plans/usage-feature.md
node_compile_hint:
  mode: first_run_provider_model_sequence_planunit
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0016
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0033
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0038
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0039
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0040
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0041
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/records/design_atoms.jsonl:atom-0047
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/source_shards/onboarding_doctor_user_decisions_20260701.json
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/source_shards/assistant_provider_wizard_proposal_20260701.json
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/source_shards/user_accepts_provider_wizard_proposal_20260701.json
- Plans/ledgers/v2/pldg-20260701-001-feature-intake/source_shards/doctor_onboarding_plan_review_20260701.json
- DL-272 footage review; integration 7d2dd568be76874ff8b4d3e82bad3701226d248c; lead BATCH-FOOTAGE-REVIEW.md, 2026-11-01.
  Source spellings are lineage, not product API.
- PM7 final delta FO-16/FO-18/FO-19; lead mail 1101140232-5344, 2026-11-01; integration 0cf2bf59e4d9048d65f56842c7b8bc75eda9be78.
  Actual 60-ui-core.js, 61-components.js, 74-screens-ready.js and 10-window.css under Concepts/onboarding/opus-5.5/src
  are source lineage only.
- 'source_ref:projects-pass2-20261103:N5/N15/N17; Jared: "I approve the outstanding questions with their recommended
  settings."; SETTINGS-PROPOSAL.md and PLANS-EDIT-PLAN.md §3 A'
source_atom_ids:
- atom-0016
- atom-0033
- atom-0038
- atom-0039
- atom-0040
- atom-0041
- atom-0047
decision_refs:
- dec-0004
- dec-0008
preserved_exact_tokens:
- Fee models
- Free Models
- paid providers
- Start with a paid provider for the most reliable setup
- Set up a paid provider
- Connected
- Needs sign-in
- Could not connect
- 'Optional: Free Models'
- top 10
- paid providers should be preferred over the free models unless the user configured the free models above the paid
  ones in the top 10 list
- assistant features may need a provider before they can run
negative_constraints:
- Do not show Free Models before the paid-provider prompt.
- Do not make Free Models the primary first-run path unless Jared later corrects this decision.
- Do not treat `Connected` or `Logged in` as equivalent to Ready.
- Do not silently fall back to unrelated paid/costed routes.
- Do not include recommended models, `Recommended for this section`, recommendation sorting/highlighting, recommendation
  confidence labels, local recommendation learning, online review lookup, or benchmark/probe calibration.
- Do not silently insert or reorder Free Models in the saved top-10 list.
- Do not prompt broad AI-provider setup before its actual owner commit, except the approved explicit Later application
  route; do not undo a committed Project when provider setup closes or fails.
owner_hints:
- Plans/Models_System.md
- Plans/Multi-Account.md
- Plans/FinalGUISpec.md
- Plans/usage-feature.md
```

### MS-121 - Free Models Availability Reason Model And Setup Eligibility

```yaml
plan_unit_id: MS-121
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: 'Free Models availability states are derived from underlying provider/account/model/setup/quota/policy
  facts and exposed through compact friendly labels while retaining canonical skip and pressure reasons. Normal unavailable
  reason priority is `Needs sign-in`, `Rate limited`, `Provider offline`, `No longer free`, `Update issue`, then `Unknown`,
  with `Multiple issues` when no single reason dominates. Setup actions delegate to the exact underlying PM provider/account
  setup surface, carry return context to the originating Free Models row/list, refresh eligibility on return, and keep
  saved top-10 order unchanged.


  DL-272 FREE-SIGNIN, 2026-11-01: Free Models sign-in waits for the person through the underlying provider’s protected
  auth flow, offers the actual page/Open/Copy fallback and Cancel, and drops late results after cancel or a fresh attempt.
  Existing accounts and saved model order are preserved.


  DL-272 FREE-DISABLE, 2026-11-01: A set-up Free Models route offers Turn off through cmd.free_models.route.disable.
  Models resolves the exact route, underlying provider and current policy scope, then disables that route for future
  selections through its sole owner. It preserves underlying credentials, other routes, saved order and already-dispatched
  work. Refusal or an unavailable owner makes no accepted change.'
gui_related: true
gui_classification_reason: Defines user-visible availability labels, setup actions, compact row reasons, and detail expansion behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- Compact rows show one top plain reason or `Multiple issues`, while expanded details may show current skip reason, underlying
  provider/account, last checked time, last successful route if known, cooldown/Retry now state if known, and source/ref.
- 'Setup labels map to account state: `Sign in`, `Set up provider`, or `Reconnect`.'
- Setup cancel or failed auth returns to the originating Free Models row/list, keeps saved top-10 unchanged, refreshes
  eligibility if possible, and shows `Still needs sign-in` or `Could not connect` without separate notification.
- Friendly availability labels map to canonical failure/pressure/receipt records and never replace source identity.
- 'DL-272 FREE-SIGNIN, 2026-11-01: Free Models sign-in waits for the person through the underlying provider’s protected
  auth flow, offers the actual page/Open/Copy fallback and Cancel, and drops late results after cancel or a fresh attempt.
  Existing accounts and saved model order are preserved.'
- 'DL-272 FREE-DISABLE, 2026-11-01: A set-up Free Models route offers Turn off through cmd.free_models.route.disable.
  Models resolves the exact route, underlying provider and current policy scope, then disables that route for future
  selections through its sole owner. It preserves underlying credentials, other routes, saved order and already-dispatched
  work. Refusal or an unavailable owner makes no accepted change.'
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Free Models availability reason mapping fixtures
  - Free Models setup return-context fixtures
risk_class: availability_reason_mapping_drift
reasoning_tier: high
context_scope: free_models_availability_and_setup
implementation_surfaces:
  - Plans/Models_System.md
  - Plans/FinalGUISpec.md
  - Plans/Multi-Account.md
  - Plans/usage-feature.md
  - Plans/Runtime_Artifacts_Panel.md
node_compile_hint:
  mode: free_models_availability_setup_planunit
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/ledgers/v2/pldg-20260629-001-feature-name/records/design_atoms.jsonl
- DL-272 footage review; integration 7d2dd568be76874ff8b4d3e82bad3701226d248c; lead BATCH-FOOTAGE-REVIEW.md, 2026-11-01.
  Source spellings are lineage, not product API.
source_atom_ids: [atom-0084, atom-0085, atom-0086, atom-0088, atom-0089, atom-0090, atom-0114, atom-0115, atom-0119, atom-0120, atom-0123, atom-0127, atom-0130, atom-0132, atom-0134, atom-0136, atom-0161, atom-0163, atom-0165, atom-0167, atom-0169, atom-0170, atom-0173, atom-0174, atom-0228, atom-0232, atom-0236, atom-0240, atom-0244, atom-0248, atom-0251, atom-0255, atom-0257, atom-0259, atom-0261, atom-0263, atom-0265, atom-0266, atom-0267, atom-0269, atom-0270, atom-0271, atom-0285, atom-0286]
preserved_exact_tokens:
  - "Needs sign-in"
  - "Rate limited"
  - "Provider offline"
  - "No longer free"
  - "Update issue"
  - "Unknown"
  - "Multiple issues"
  - "Set up provider"
  - "Sign in"
  - "Reconnect"
  - "Still needs sign-in"
  - "Could not connect"
  - "originating Free Models row/list"
negative_constraints:
  - Do not collect or store underlying provider credentials inside the Free Models provider.
  - Do not expose import/runtime jargon in the normal Free Models setup path.
  - Do not create separate notifications for setup cancel or failed auth returns.
  - Do not show raw provider error payloads in normal expanded availability rows.
owner_hints:
  - Plans/Models_System.md
  - Plans/FinalGUISpec.md
  - Plans/Multi-Account.md
  - Plans/usage-feature.md
```

## Ledger Compile Addendum - pldg-20260703-001-feature-intake

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260703-001-feature-intake` into this owner doc. The ledger remains source/planning memory; these PlanUnits are the live canonical evidence. This compile does not create WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or a governance seal.

### MS-123 - P0-PROVIDER-METADATA-REPLAY

```yaml
plan_unit_id: MS-123
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  P0-PROVIDER-METADATA-REPLAY (P0) is compiled as canonical Puppet Master intent for Provider-native reasoning/thinking/message metadata replay: Add ProviderNativeMetadataPolicy table: per provider/model capability, fields to retain, redact, drop-on-cross-provider, replay-only-same-account, or canonicalize. Include cache keys and model catalog version. The preserved PM gap/delta is: Need a typed provider-native artifact replay/drop/canonicalize policy for thinking blocks, signatures, reasoning IDs, nullable content, model variants, image/video content, provider account scoping. The observed external-repo signal remains source-lineage evidence: Cline PRs/issues target model catalogs, reasoning effort controls, provider IDs, image capability omission, transient empty model responses, string agent messages, tool invocation repair; Pi issues include thinking-block normalization and Bedrock/OpenAI Responses provider work; Codex PR scopes model cache by provider/account.
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- Switching provider/model never replays incompatible native reasoning blocks.
- Model cache scoped by provider+account+capability catalog version.
- Image/tool/reasoning content gates check capabilities before sending.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Switching provider/model never replays incompatible native reasoning blocks.
- Model cache scoped by provider+account+capability catalog version.
- Image/tool/reasoning content gates check capabilities before sending.
risk_class: p0_provider_capability_and_metadata_hardening
reasoning_tier: high
context_scope: provider_capability_and_metadata
implementation_surfaces:
- Plans/Models_System.md
- Plans/CLI_Bridged_Providers.md
- Plans/Prompt_Pipeline.md
- Plans/Multi-Account.md
node_compile_hint:
  mode: p0_provider_metadata_replay
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0010
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0010
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0006/P0-PROVIDER-METADATA-REPLAY@line=6
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0006/P0-PROVIDER-METADATA-REPLAY
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_external_repo_action_backlog_2026-07-03.jsonl:6
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md:833-1329
source_atom_ids:
- atom-0010
external_atom_id: extrepo-20260703-0006
source_row_id: P0-PROVIDER-METADATA-REPLAY
priority: P0
finding_family: Provider-native reasoning/thinking/message metadata replay
source_repos:
- cline/cline
- agent0ai/agent-zero
- earendil-works/pi
- openai/codex
target_docs:
- Plans/Models_System.md
- Plans/CLI_Bridged_Providers.md
- Plans/Prompt_Pipeline.md
- Plans/Multi-Account.md
owner_hints:
- Plans/Models_System.md
- Plans/CLI_Bridged_Providers.md
- Plans/Prompt_Pipeline.md
- Plans/Multi-Account.md
preserved_exact_tokens:
- extrepo-20260703-0006
- P0-PROVIDER-METADATA-REPLAY
- P0
- Provider-native reasoning/thinking/message metadata replay
- cline/cline
- agent0ai/agent-zero
- earendil-works/pi
- openai/codex
negative_constraints: []
observed_signal: Cline PRs/issues target model catalogs, reasoning effort controls, provider IDs, image capability omission, transient empty model responses, string agent messages, tool invocation repair; Pi issues include thinking-block normalization and Bedrock/OpenAI Responses provider work; Codex PR scopes model cache by provider/account.
pm_current_coverage: PM has requested/effective provider/model/account identity and provider facade normalization.
pm_gap_or_delta: Need a typed provider-native artifact replay/drop/canonicalize policy for thinking blocks, signatures, reasoning IDs, nullable content, model variants, image/video content, provider account scoping.
proposal_or_recommendation: 'Add ProviderNativeMetadataPolicy table: per provider/model capability, fields to retain, redact, drop-on-cross-provider, replay-only-same-account, or canonicalize. Include cache keys and model catalog version.'
compile_disposition: create_new_planunit
```

### MS-124 - P0-PROVIDER-CAPABILITY-EPOCH

```yaml
plan_unit_id: MS-124
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  P0-PROVIDER-CAPABILITY-EPOCH (P0) is compiled as canonical Puppet Master intent for Provider capability epoch and model-switch sanitizer: Imported external-repo finding extrepo-20260703-0023 / P0-PROVIDER-CAPABILITY-EPOCH (P0). The preserved PM gap/delta is: Extend ContextEpoch with ProviderCapabilityEpoch: metadata source, freshness, account/profile scope, route-imposed limits, dynamic discovery provenance, and model-switch sanitizer. The observed external-repo signal remains source-lineage evidence: Static/stale/route-specific model metadata caused wrong context windows, ghost models, maxTokens/context mismatch, and dynamic local model discovery needs.
gui_related: false
gui_classification_reason: Backend/orchestration contract; not itself GUI implementation work.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- Stale static catalog warning
- Route-imposed context lower than provider-native context is honored
- Switching from vision/thinking model strips or blocks incompatible history with receipt
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Stale static catalog warning
- Route-imposed context lower than provider-native context is honored
- Switching from vision/thinking model strips or blocks incompatible history with receipt
risk_class: p0_provider_capability_and_metadata_hardening
reasoning_tier: high
context_scope: provider_capability_and_metadata
implementation_surfaces:
- Plans/Models_System.md
- Plans/Provider_OpenCode.md
- Plans/CLI_Bridged_Providers.md
- Plans/Prompt_Pipeline.md
node_compile_hint:
  mode: p0_provider_capability_epoch
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0027
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0027
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0023/P0-PROVIDER-CAPABILITY-EPOCH@line=23
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0023/P0-PROVIDER-CAPABILITY-EPOCH
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_second_pass_delta_backlog_2026-07-03.jsonl:3
source_atom_ids:
- atom-0027
external_atom_id: extrepo-20260703-0023
source_row_id: P0-PROVIDER-CAPABILITY-EPOCH
priority: P0
finding_family: Provider capability epoch and model-switch sanitizer
source_repos:
- cline/cline
- earendil-works/pi
- anomalyco/opencode
target_docs:
- Plans/Models_System.md
- Plans/Provider_OpenCode.md
- Plans/CLI_Bridged_Providers.md
- Plans/Prompt_Pipeline.md
owner_hints:
- Plans/Models_System.md
- Plans/Provider_OpenCode.md
- Plans/CLI_Bridged_Providers.md
- Plans/Prompt_Pipeline.md
preserved_exact_tokens:
- extrepo-20260703-0023
- P0-PROVIDER-CAPABILITY-EPOCH
- P0
- Provider capability epoch and model-switch sanitizer
- cline/cline
- earendil-works/pi
- anomalyco/opencode
negative_constraints: []
observed_signal: Static/stale/route-specific model metadata caused wrong context windows, ghost models, maxTokens/context mismatch, and dynamic local model discovery needs.
pm_current_coverage: PM has provider/model requested/effective identity and prior ContextEpoch recommendation.
pm_gap_or_delta: 'Extend ContextEpoch with ProviderCapabilityEpoch: metadata source, freshness, account/profile scope, route-imposed limits, dynamic discovery provenance, and model-switch sanitizer.'
compile_disposition: create_new_planunit
```

### MS-125 - P0-REASONING-REPLAY-MATRIX

```yaml
plan_unit_id: MS-125
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  P0-REASONING-REPLAY-MATRIX (P0) is compiled as canonical Puppet Master intent for Cross-provider reasoning/thinking replay/drop matrix: Imported external-repo finding extrepo-20260703-0024 / P0-REASONING-REPLAY-MATRIX (P0). The preserved PM gap/delta is: Add explicit ProviderNativeReplayMatrix fields for reasoning_content required/forbidden, signatures, user-first role order, images, tool-result role mapping, and same-delta ordering. The observed external-repo signal remains source-lineage evidence: DeepSeek, Kimi, MiMo, HuggingFace, OpenRouter, GLM, and Claude-like routes fail when reasoning_content/details/signatures/role order are replayed or dropped incorrectly.
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- Multi-turn tool-call replay tests for DeepSeek/Kimi/MiMo/Claude-compatible routes
- Model-switch tests from thinking to non-thinking models
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Multi-turn tool-call replay tests for DeepSeek/Kimi/MiMo/Claude-compatible routes
- Model-switch tests from thinking to non-thinking models
risk_class: p0_provider_capability_and_metadata_hardening
reasoning_tier: high
context_scope: provider_capability_and_metadata
implementation_surfaces:
- Plans/Models_System.md
- Plans/Prompt_Pipeline.md
- Plans/CLI_Bridged_Providers.md
- Plans/Provider_OpenCode.md
node_compile_hint:
  mode: p0_reasoning_replay_matrix
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0028
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0028
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0024/P0-REASONING-REPLAY-MATRIX@line=24
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0024/P0-REASONING-REPLAY-MATRIX
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_second_pass_delta_backlog_2026-07-03.jsonl:4
source_atom_ids:
- atom-0028
external_atom_id: extrepo-20260703-0024
source_row_id: P0-REASONING-REPLAY-MATRIX
priority: P0
finding_family: Cross-provider reasoning/thinking replay/drop matrix
source_repos:
- anomalyco/opencode
- earendil-works/pi
- agent0ai/agent-zero
target_docs:
- Plans/Models_System.md
- Plans/Prompt_Pipeline.md
- Plans/CLI_Bridged_Providers.md
- Plans/Provider_OpenCode.md
owner_hints:
- Plans/Models_System.md
- Plans/Prompt_Pipeline.md
- Plans/CLI_Bridged_Providers.md
- Plans/Provider_OpenCode.md
preserved_exact_tokens:
- extrepo-20260703-0024
- P0-REASONING-REPLAY-MATRIX
- P0
- Cross-provider reasoning/thinking replay/drop matrix
- anomalyco/opencode
- earendil-works/pi
- agent0ai/agent-zero
negative_constraints: []
observed_signal: DeepSeek, Kimi, MiMo, HuggingFace, OpenRouter, GLM, and Claude-like routes fail when reasoning_content/details/signatures/role order are replayed or dropped incorrectly.
pm_current_coverage: Prior report recommended provider-native metadata policy; PM has bridge/provider planning docs.
pm_gap_or_delta: Add explicit ProviderNativeReplayMatrix fields for reasoning_content required/forbidden, signatures, user-first role order, images, tool-result role mapping, and same-delta ordering.
compile_disposition: create_new_planunit
```

### MS-126 - P0-EFFORT-POLICY-SETTLEMENT

```yaml
plan_unit_id: MS-126
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  P0-EFFORT-POLICY-SETTLEMENT (P0) is compiled as canonical Puppet Master intent for Reasoning/thinking/effort requested-vs-effective: Add EffortSettlementReceipt with requested_effort, policy_effort, effective_wire_effort, provider_native_field, display_label, support_source, transform_version, fallback_reason, reset_detection, first_response_latency_bucket, and model-switch replay rule. The preserved PM gap/delta is: PM needs a settlement object that proves whether effort was honored, clamped, ignored, transformed, blocked, reset during continuation, or unsupported per provider attempt and per child/subagent. The observed external-repo signal remains source-lineage evidence: OpenCode issues report subagent reasoning-effort config gaps, Anthropic thinking signature failures, and TUI display mismatches; Codex issues report reasoning resetting, ignored custom model slugs, xhigh stalls, and model/effort change failures; Pi and Cline show provider-specific thinking controls causing errors or
  stale settings.
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- A model switch, compaction, resume, or subagent spawn emits a fresh effort settlement.
- Unsupported xhigh/high cannot display as honored.
- If provider accepts request but GUI label lags, diagnostic flags display_mismatch.
- Stalls before first token/reasoning item are typed separately from ordinary thinking time.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- A model switch, compaction, resume, or subagent spawn emits a fresh effort settlement.
- Unsupported xhigh/high cannot display as honored.
- If provider accepts request but GUI label lags, diagnostic flags display_mismatch.
- Stalls before first token/reasoning item are typed separately from ordinary thinking time.
risk_class: p0_provider_capability_and_metadata_hardening
reasoning_tier: high
context_scope: provider_capability_and_metadata
implementation_surfaces:
- Plans/Models_System.md
- Plans/Provider_OpenCode.md
- Plans/Goal_Runtime_System.md
- Plans/usage-feature.md
node_compile_hint:
  mode: p0_effort_policy_settlement
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0060
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0060
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0056/P0-EFFORT-POLICY-SETTLEMENT@line=56
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0056/P0-EFFORT-POLICY-SETTLEMENT
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_missed_domains_backlog_2026-07-03.jsonl:2
source_atom_ids:
- atom-0060
external_atom_id: extrepo-20260703-0056
source_row_id: P0-EFFORT-POLICY-SETTLEMENT
priority: P0
finding_family: Reasoning/thinking/effort requested-vs-effective
source_repos:
- OpenCode
- Codex
- Cline
- Pi
target_docs:
- Plans/Models_System.md
- Plans/Provider_OpenCode.md
- Plans/Goal_Runtime_System.md
- Plans/usage-feature.md
owner_hints:
- Plans/Models_System.md
- Plans/Provider_OpenCode.md
- Plans/Goal_Runtime_System.md
- Plans/usage-feature.md
preserved_exact_tokens:
- extrepo-20260703-0056
- P0-EFFORT-POLICY-SETTLEMENT
- P0
- Reasoning/thinking/effort requested-vs-effective
- OpenCode
- Codex
- Cline
- Pi
negative_constraints: []
observed_signal: OpenCode issues report subagent reasoning-effort config gaps, Anthropic thinking signature failures, and TUI display mismatches; Codex issues report reasoning resetting, ignored custom model slugs, xhigh stalls, and model/effort change failures; Pi and Cline show provider-specific thinking controls causing errors or stale settings.
pm_current_coverage: Models_System already requires requested effort, effective provider wire value, unsupported/clamped effort disclosure, and runtime-qualified effort capability.
pm_gap_or_delta: PM needs a settlement object that proves whether effort was honored, clamped, ignored, transformed, blocked, reset during continuation, or unsupported per provider attempt and per child/subagent.
proposal_or_recommendation: Add EffortSettlementReceipt with requested_effort, policy_effort, effective_wire_effort, provider_native_field, display_label, support_source, transform_version, fallback_reason, reset_detection, first_response_latency_bucket, and model-switch replay rule.
compile_disposition: create_new_planunit
```

### MS-127 - P0-PROVIDER-CAPABILITY-EPOCH-2

```yaml
plan_unit_id: MS-127
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  P0-PROVIDER-CAPABILITY-EPOCH-2 (P0) is compiled as canonical Puppet Master intent for Provider/model capability freshness and route-specific support: Define ProviderCapabilityEpoch with source, fetched_at, account/profile scope, route scope, provider endpoint, cache policy, modalities, tool capability, reasoning support, context limits, usage fields, transport support, evidence state, and invalidation triggers. The preserved PM gap/delta is: Capabilities need epoch identity and source confidence across model catalog, context window, cache support, tool-calling, vision/media, reasoning effort, usage accounting, transport, and provider-native replay. The observed external-repo signal remains source-lineage evidence: Repos show stale/wrong context-window metadata, route-specific limits, ghost models, model variant quirks, modality gaps, effort support uncertainty, and provider-native reasoning/tool replay drift.
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- Changing account/profile/route/model invalidates capability epoch.
- Unknown or stale capabilities cannot present controls as supported.
- Model limit and cached-token accounting show measured/provider_reported/estimated/unknown.
- Provider-native replay rules are keyed by epoch.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Changing account/profile/route/model invalidates capability epoch.
- Unknown or stale capabilities cannot present controls as supported.
- Model limit and cached-token accounting show measured/provider_reported/estimated/unknown.
- Provider-native replay rules are keyed by epoch.
risk_class: p0_provider_capability_and_metadata_hardening
reasoning_tier: high
context_scope: provider_capability_and_metadata
implementation_surfaces:
- Plans/Models_System.md
- Plans/Provider_OpenCode.md
- Plans/MCP_Integration.md
- Plans/usage-feature.md
node_compile_hint:
  mode: p0_provider_capability_epoch_2
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0064
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0064
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0060/P0-PROVIDER-CAPABILITY-EPOCH-2@line=60
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0060/P0-PROVIDER-CAPABILITY-EPOCH-2
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_missed_domains_backlog_2026-07-03.jsonl:6
source_atom_ids:
- atom-0064
external_atom_id: extrepo-20260703-0060
source_row_id: P0-PROVIDER-CAPABILITY-EPOCH-2
priority: P0
finding_family: Provider/model capability freshness and route-specific support
source_repos:
- OpenCode
- Cline
- Pi
- Codex
target_docs:
- Plans/Models_System.md
- Plans/Provider_OpenCode.md
- Plans/MCP_Integration.md
- Plans/usage-feature.md
owner_hints:
- Plans/Models_System.md
- Plans/Provider_OpenCode.md
- Plans/MCP_Integration.md
- Plans/usage-feature.md
preserved_exact_tokens:
- extrepo-20260703-0060
- P0-PROVIDER-CAPABILITY-EPOCH-2
- P0
- Provider/model capability freshness and route-specific support
- OpenCode
- Cline
- Pi
- Codex
negative_constraints: []
observed_signal: Repos show stale/wrong context-window metadata, route-specific limits, ghost models, model variant quirks, modality gaps, effort support uncertainty, and provider-native reasoning/tool replay drift.
pm_current_coverage: Models_System has provider-owned catalogs, capability/cost gating, requested/effective identity, provider capability matrix application gate, and Vision Bridge route resolution.
pm_gap_or_delta: Capabilities need epoch identity and source confidence across model catalog, context window, cache support, tool-calling, vision/media, reasoning effort, usage accounting, transport, and provider-native replay.
proposal_or_recommendation: Define ProviderCapabilityEpoch with source, fetched_at, account/profile scope, route scope, provider endpoint, cache policy, modalities, tool capability, reasoning support, context limits, usage fields, transport support, evidence state, and invalidation triggers.
compile_disposition: create_new_planunit
```

### MS-128 - P1-MODEL-SELECTION-ROUTER

```yaml
plan_unit_id: MS-128
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  P1-MODEL-SELECTION-ROUTER (P1) is compiled as canonical Puppet Master intent for Model selection per role/skill/tool/subagent: Add ModelSelectionRouter with task_kind, risk_class, context_size, modalities, tool_need, verification_tier, cost_policy, latency_policy, provider availability, and fallback chain. Do not hardcode model names; use capability tiers. The preserved PM gap/delta is: PM should map tasks to model/effort through a scored router instead of static defaults while preserving user policy and certification-tier rules. The observed external-repo signal remains source-lineage evidence: Codex discussions request per-skill model selection and issues show custom subagent model config not honored; OpenCode issues request model variants and subagent model/effort selection; Cline SDK centralizes session/Plan/Act coordination and provider migration.
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- Low-risk summarization can select cheaper model only when certification policy allows.
- Verifier/adjudicator model cannot downgrade below risk tier.
- Router output is requested/effective and auditable.
- User can pin or forbid providers per project/account.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Low-risk summarization can select cheaper model only when certification policy allows.
- Verifier/adjudicator model cannot downgrade below risk tier.
- Router output is requested/effective and auditable.
- User can pin or forbid providers per project/account.
risk_class: p1_provider_capability_and_metadata_hardening
reasoning_tier: standard
context_scope: provider_capability_and_metadata
implementation_surfaces:
- Plans/Models_System.md
- Plans/Goal_Runtime_System.md
- Plans/Plan_To_Node_Compilation.md
node_compile_hint:
  mode: p1_model_selection_router
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0068
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0068
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0064/P1-MODEL-SELECTION-ROUTER@line=64
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0064/P1-MODEL-SELECTION-ROUTER
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_missed_domains_backlog_2026-07-03.jsonl:10
source_atom_ids:
- atom-0068
external_atom_id: extrepo-20260703-0064
source_row_id: P1-MODEL-SELECTION-ROUTER
priority: P1
finding_family: Model selection per role/skill/tool/subagent
source_repos:
- Codex
- OpenCode
- Cline
target_docs:
- Plans/Models_System.md
- Plans/Goal_Runtime_System.md
- Plans/Plan_To_Node_Compilation.md
owner_hints:
- Plans/Models_System.md
- Plans/Goal_Runtime_System.md
- Plans/Plan_To_Node_Compilation.md
preserved_exact_tokens:
- extrepo-20260703-0064
- P1-MODEL-SELECTION-ROUTER
- P1
- Model selection per role/skill/tool/subagent
- Codex
- OpenCode
- Cline
negative_constraints: []
observed_signal: Codex discussions request per-skill model selection and issues show custom subagent model config not honored; OpenCode issues request model variants and subagent model/effort selection; Cline SDK centralizes session/Plan/Act coordination and provider migration.
pm_current_coverage: PM already has provider/model precedence by scope. Goal Runtime model-role policy is retired by DL-478; Goals use the initiating chat model.
pm_gap_or_delta: PM should map tasks to model/effort through a scored router instead of static defaults while preserving user policy and certification-tier rules.
proposal_or_recommendation: Add ModelSelectionRouter with task_kind, risk_class, context_size, modalities, tool_need, verification_tier, cost_policy, latency_policy, provider availability, and fallback chain. Do not hardcode model names; use capability tiers.
compile_disposition: create_new_planunit
```

### MS-129 - P2-MODEL-CATALOG-CONFIDENCE-UI

```yaml
plan_unit_id: MS-129
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  P2-MODEL-CATALOG-CONFIDENCE-UI (P2) is compiled as canonical Puppet Master intent for Provider/catalog
  confidence and user explanation: Add ModelCapabilityConfidence UI: verified_live, provider_reported,
  inferred, configured_static, stale, unknown, unsupported, with last_refresh and route/account scope.
  The preserved PM gap/delta is: Expose capability source confidence in Settings/model picker so users
  understand why a model shows/hides vision, effort, cache, or context controls. The observed external-
  repo signal remains source-lineage evidence: Recent issues show model catalogs with wrong context
  windows, missing modalities, ghost models, static capability assumptions, and route-specific gaps. An
  exact unlisted name is validated by one small call before saving, never saved on refusal or unreachable
  service. Name acceptance proves no feature; unknown vision/effort/cache/context remains unknown until
  the concrete route proves it.
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- A custom OpenAI-compatible model with unknown vision shows unknown/not supported until proven.
- User can refresh/retest capability.
- Hidden controls include reason.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- A custom OpenAI-compatible model with unknown vision shows unknown/not supported until proven.
- User can refresh/retest capability.
- Hidden controls include reason.
risk_class: p2_provider_capability_and_metadata_coverage
reasoning_tier: standard
context_scope: provider_capability_and_metadata
implementation_surfaces:
- Plans/Models_System.md
- Plans/FinalGUISpec.md
- Plans/Provider_OpenCode.md
node_compile_hint:
  mode: p2_model_catalog_confidence_ui
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0077
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0077
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0073/P2-MODEL-CATALOG-CONFIDENCE-UI@line=73
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0073/P2-MODEL-CATALOG-CONFIDENCE-UI
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_missed_domains_backlog_2026-07-03.jsonl:19
source_atom_ids:
- atom-0077
external_atom_id: extrepo-20260703-0073
source_row_id: P2-MODEL-CATALOG-CONFIDENCE-UI
priority: P2
finding_family: Provider/catalog confidence and user explanation
source_repos:
- OpenCode
- Cline
- Pi
target_docs:
- Plans/Models_System.md
- Plans/FinalGUISpec.md
- Plans/Provider_OpenCode.md
owner_hints:
- Plans/Models_System.md
- Plans/FinalGUISpec.md
- Plans/Provider_OpenCode.md
preserved_exact_tokens:
- extrepo-20260703-0073
- P2-MODEL-CATALOG-CONFIDENCE-UI
- P2
- Provider/catalog confidence and user explanation
- OpenCode
- Cline
- Pi
negative_constraints: []
observed_signal: Recent issues show model catalogs with wrong context windows, missing modalities, ghost models, static capability assumptions, and route-specific gaps.
pm_current_coverage: Models_System has provider-owned catalogs and evidence states; GUI disclosure surfaces exist.
pm_gap_or_delta: Expose capability source confidence in Settings/model picker so users understand why a model shows/hides vision, effort, cache, or context controls.
proposal_or_recommendation: 'Add ModelCapabilityConfidence UI: verified_live, provider_reported, inferred, configured_static, stale, unknown, unsupported, with last_refresh and route/account scope.'
compile_disposition: create_new_planunit
```

### MS-130 - P0-ENTITLEMENT-QUOTA-SETTLEMENT

```yaml
plan_unit_id: MS-130
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: 'P0-ENTITLEMENT-QUOTA-SETTLEMENT (P0) is compiled as canonical Puppet Master intent for Provider/product
  entitlement, quota, credit, subscription, and rate-limit state: Imported external-repo finding extrepo-20260703-0079
  / P0-ENTITLEMENT-QUOTA-SETTLEMENT (P0). The preserved PM gap/delta is: UsageCacheEnvelope and model/provider identity
  covered token accounting, but PM also needs billing/entitlement/quota classification and user-visible remediation.
  The observed external-repo signal remains source-lineage evidence: OpenCode recent issues include active subscription
  reporting as free-tier exceeded. | Cline recent issues include payment succeeding but no credits. | Warp fixed quota/credit
  errors being misclassified as Warp faults. | Codex issue #20301 shows token-cache/cost anomalies can be operationally
  severe.'
gui_related: true
gui_classification_reason: Target docs include GUI/UI command or user-visible surfaces; mixed work is conservatively GUI-related.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- 'Every provider attempt returns EntitlementQuotaSettlement: quota_exhausted|billing_inactive|subscription_mismatch|rate_limited|cache_anomaly|provider_fault|pm_fault|unknown.'
- Quota/credit/subscription errors are not shown as generic PM faults.
- Usage anomaly guard ties cache-hit drop, context size, selected model, account, and billing state into one diagnostic bundle.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- 'Every provider attempt returns EntitlementQuotaSettlement: quota_exhausted|billing_inactive|subscription_mismatch|rate_limited|cache_anomaly|provider_fault|pm_fault|unknown.'
- Quota/credit/subscription errors are not shown as generic PM faults.
- Usage anomaly guard ties cache-hit drop, context size, selected model, account, and billing state into one diagnostic bundle.
risk_class: p0_provider_capability_and_metadata_hardening
reasoning_tier: high
context_scope: provider_capability_and_metadata
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: p0_entitlement_quota_settlement
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0083
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0083
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0079/P0-ENTITLEMENT-QUOTA-SETTLEMENT@line=79
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0079/P0-ENTITLEMENT-QUOTA-SETTLEMENT
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/pm_final_external_repo_closure_backlog_2026-07-03.jsonl:6
source_atom_ids:
- atom-0083
external_atom_id: extrepo-20260703-0079
source_row_id: P0-ENTITLEMENT-QUOTA-SETTLEMENT
priority: P0
finding_family: Provider/product entitlement, quota, credit, subscription, and rate-limit state
target_docs:
- Models_System.md
- Provider_OpenCode.md
- FinalGUISpec.md
- Runtime_Artifacts_Panel.md
- Contracts_V0.md
owner_hints:
- Models_System.md
- Provider_OpenCode.md
- FinalGUISpec.md
- Runtime_Artifacts_Panel.md
- Contracts_V0.md
preserved_exact_tokens:
- extrepo-20260703-0079
- P0-ENTITLEMENT-QUOTA-SETTLEMENT
- P0
- Provider/product entitlement, quota, credit, subscription, and rate-limit state
negative_constraints: []
observed_signal: 'OpenCode recent issues include active subscription reporting as free-tier exceeded. | Cline recent issues include payment succeeding but no credits. | Warp fixed quota/credit errors being misclassified as Warp faults. | Codex issue #20301 shows token-cache/cost anomalies can be operationally severe.'
pm_gap_or_delta: 'UsageCacheEnvelope and model/provider identity covered token accounting, but PM also needs billing/entitlement/quota classification and user-visible remediation. '
relationship_to_prior_reports: New P0 operational UX/cost surface.
compile_disposition: create_new_planunit
```

### MS-131 - provider_policy

```yaml
plan_unit_id: MS-131
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  provider_policy (P0) is compiled as canonical Puppet Master intent for provider_policy: Add ProviderPolicyRuleset owner section and precedence rules The preserved PM gap/delta is: Provider use policy not separated from generic permissions with same clarity The observed external-repo signal remains source-lineage evidence: OpenCode v2 separates provider config from provider policy with wildcard/precedence
gui_related: false
gui_classification_reason: Backend/orchestration contract; not itself GUI implementation work.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- Provider denied/configured fixtures
- repo cannot re-enable user deny
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Provider denied/configured fixtures
- repo cannot re-enable user deny
risk_class: p0_provider_capability_and_metadata_hardening
reasoning_tier: high
context_scope: provider_capability_and_metadata
implementation_surfaces:
- Plans/Models_System.md
- Plans/Permissions_System.md
- Plans/Multi-Account.md
node_compile_hint:
  mode: provider_policy
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0106
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0106
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0102/provider_policy@line=102
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0102/provider_policy
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/opencode_pm_plan_change_matrix.csv:4
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md:3448-3472
source_atom_ids:
- atom-0106
external_atom_id: extrepo-20260703-0102
source_row_id: provider_policy
priority: P0
finding_family: provider_policy
target_docs:
- Plans/Models_System.md
- Plans/Permissions_System.md
- Plans/Multi-Account.md
owner_hints:
- Plans/Models_System.md
- Plans/Permissions_System.md
- Plans/Multi-Account.md
preserved_exact_tokens:
- extrepo-20260703-0102
- provider_policy
- P0
negative_constraints: []
observed_signal: OpenCode v2 separates provider config from provider policy with wildcard/precedence
pm_current_coverage: Requested/effective model/account identity and permission ceilings
pm_gap_or_delta: Provider use policy not separated from generic permissions with same clarity
proposal_or_recommendation: Add ProviderPolicyRuleset owner section and precedence rules
compile_disposition: create_new_planunit
```

### MS-132 - provider_metadata_replay

```yaml
plan_unit_id: MS-132
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  provider_metadata_replay (P0) is compiled as canonical Puppet Master intent for provider_metadata_replay: Add ProviderMetadataReplayPolicy by provider/model/context boundary The preserved PM gap/delta is: No explicit provider-native replay-required/forbidden matrix The observed external-repo signal remains source-lineage evidence: Anthropic thinking/signature preservation PRs; stale provider item ID fixes
gui_related: true
gui_classification_reason: User-visible GUI, built-in terminal, accessibility, visual, multimodal, or desktop surface is directly implicated.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- Anthropic/OpenAI/Copilot replay/model-switch tests
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Anthropic/OpenAI/Copilot replay/model-switch tests
risk_class: p0_provider_capability_and_metadata_hardening
reasoning_tier: high
context_scope: provider_capability_and_metadata
implementation_surfaces:
- Plans/Models_System.md
- Plans/CLI_Bridged_Providers.md
- Plans/Prompt_Pipeline.md
node_compile_hint:
  mode: provider_metadata_replay
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0107
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0107
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0103/provider_metadata_replay@line=103
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0103/provider_metadata_replay
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/opencode_pm_plan_change_matrix.csv:5
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md:3448-3472
source_atom_ids:
- atom-0107
external_atom_id: extrepo-20260703-0103
source_row_id: provider_metadata_replay
priority: P0
finding_family: provider_metadata_replay
target_docs:
- Plans/CLI_Bridged_Providers.md
- Plans/Prompt_Pipeline.md
- Plans/Models_System.md
owner_hints:
- Plans/CLI_Bridged_Providers.md
- Plans/Prompt_Pipeline.md
- Plans/Models_System.md
preserved_exact_tokens:
- extrepo-20260703-0103
- provider_metadata_replay
- P0
negative_constraints: []
observed_signal: Anthropic thinking/signature preservation PRs; stale provider item ID fixes
pm_current_coverage: Bridge preserves normalized provider output; reasoning blocks replay-safe
pm_gap_or_delta: No explicit provider-native replay-required/forbidden matrix
proposal_or_recommendation: Add ProviderMetadataReplayPolicy by provider/model/context boundary
compile_disposition: create_new_planunit
```

### MS-133 - provider_error_observability

```yaml
plan_unit_id: MS-133
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  provider_error_observability (P1) is compiled as canonical Puppet Master intent for provider_error_observability: Add ProviderErrorEnvelope fields: HTTP/status/body-class/request-id/retryability The preserved PM gap/delta is: Need provider error detail minimums per endpoint type The observed external-repo signal remains source-lineage evidence: Generic provider returned error issues, custom provider config forwarding bugs
gui_related: false
gui_classification_reason: Backend/orchestration contract; not itself GUI implementation work.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- Provider error fixtures for OpenAI-compatible, Kimi, OpenRouter, Copilot
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
- Provider error fixtures for OpenAI-compatible, Kimi, OpenRouter, Copilot
risk_class: p1_provider_capability_and_metadata_hardening
reasoning_tier: standard
context_scope: provider_capability_and_metadata
implementation_surfaces:
- Plans/Models_System.md
- Plans/CLI_Bridged_Providers.md
- Plans/Runtime_Artifacts_Panel.md
node_compile_hint:
  mode: provider_error_observability
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0114
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0114
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0110/provider_error_observability@line=110
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/02_LEDGER_READY_ATOMS.jsonl:extrepo-20260703-0110/provider_error_observability
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/04_EVIDENCE_REGISTRY.json
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/raw_source_artifacts/opencode_pm_plan_change_matrix.csv:12
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/01_FULL_SOURCE_PACKET.md:3448-3472
source_atom_ids:
- atom-0114
external_atom_id: extrepo-20260703-0110
source_row_id: provider_error_observability
priority: P1
finding_family: provider_error_observability
target_docs:
- Plans/CLI_Bridged_Providers.md
- Plans/Models_System.md
- Plans/Runtime_Artifacts_Panel.md
owner_hints:
- Plans/CLI_Bridged_Providers.md
- Plans/Models_System.md
- Plans/Runtime_Artifacts_Panel.md
preserved_exact_tokens:
- extrepo-20260703-0110
- provider_error_observability
- P1
negative_constraints: []
observed_signal: Generic provider returned error issues, custom provider config forwarding bugs
pm_current_coverage: Bridge preserves errors/truncation/usage/correlation IDs
pm_gap_or_delta: Need provider error detail minimums per endpoint type
proposal_or_recommendation: 'Add ProviderErrorEnvelope fields: HTTP/status/body-class/request-id/retryability'
compile_disposition: create_new_planunit
```

### MS-134 - Platform Specs Retirement And Capability Snapshot Authority

```yaml
plan_unit_id: MS-134
unit_type: constraint
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Models_System owns the active provider/model capability snapshot authority for
  context-window and max-token limits, fallback-chain eligibility, capability
  provenance, and requested/effective model disclosure. Legacy `platform_specs`
  and `platform_specs.rs` are retired source-lineage only and must not be called
  as active capability functions such as `platform_specs::context_window(provider)`
  or `platform_specs::fallback_model_ids(platform)`.
gui_related: false
gui_classification_reason: This unit defines provider/model capability authority and runtime data contracts, not visual presentation.
depends_on: [MS-017, MS-083]
unblocks: [ACD-009, ACD-184, ACD-220, ACD-255, ACD-257, ACD-262, ACD-268]
acceptance_criteria:
  - Active context-window and max-token consumers use Models_System capability snapshot fields.
  - Active fallback consumers use `fallback_chain[]`; `fallback_model_ids[]` is compatibility projection only.
  - Capability snapshots carry provider/model/source provenance, verification state, and staleness state.
  - Requested/effective model identity, fallback, clamp, unsupported, opaque, inferred, and stale states remain visible to consumers.
  - Legacy `platform_specs` and `platform_specs.rs` are present only in explicit source-lineage or compatibility notes.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py lint-contractrefs
risk_class: platform_specs_authority_regression
reasoning_tier: high
context_scope: provider_model_capability_authority
implementation_surfaces:
  - Plans/Models_System.md
  - Plans/assistant-chat-design.md
  - Plans/Contracts_V0.md
  - Plans/Provider_OpenCode.md
node_compile_hint:
  mode: platform_specs_retirement_capability_snapshot_authority
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - fablereport.md
  - Plans/.audits/fable-20260706/buildability_repair_registry.jsonl:7
source_atom_ids: []
preserved_exact_tokens:
  - "`platform_specs`"
  - "`platform_specs.rs`"
  - "`context_window_tokens`"
  - "`max_input_tokens`"
  - "`max_output_tokens`"
  - "`effective_context_window_tokens`"
  - "`fallback_chain[]`"
  - "`fallback_model_ids[]`"
negative_constraints:
  - Do not call `platform_specs::context_window(provider)` as active context-window authority.
  - Do not call `platform_specs::fallback_model_ids(platform)` as active fallback authority.
  - Do not treat Provider_OpenCode, Assistant Chat, Contracts_V0, or CLI bridge docs as replacement owners for provider/model capability snapshot fields.
compatibility_only_notes:
  - Legacy platform_specs tokens remain traceable only as source-lineage from the removed Rust/Iced implementation.
owner_hints:
  - Plans/Models_System.md
  - Plans/assistant-chat-design.md
  - Plans/Contracts_V0.md
  - Plans/Provider_OpenCode.md
```

## FABLE Residual Models Contract Cleanup Addendum - 2026-07-07

This addendum closes only residual FABLE Critical/High Models rows named by the FABLE registry. It does not redo platform_specs retirement, GUI wiring, or provider runtime implementation.

### MS-135 - Provider Capability, Fallback, Lifecycle, And Error Schema Closure

```yaml
plan_unit_id: MS-135
unit_type: schema_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Models_System owns the residual provider/model schema gaps for Gemini provider variants, ProviderCapabilityEpoch
  merge rules, fallback chain limits, resolver examples, lifecycle transitions, effort settlement, model routing,
  entitlement quota settlement, provider policy rules, metadata replay, and provider error envelopes. These contracts
  extend MS-134 without reactivating legacy platform_specs authority.
gui_related: true
gui_classification_reason: Mostly backend provider/model contracts, but the unit also assigns model-picker visibility_state per lifecycle state and the unknown-price display, which are user-visible GUI presentation.
depends_on: [MS-017, MS-031, MS-083, MS-124, MS-127, MS-134, MA-067]
unblocks: []
acceptance_criteria:
  - Gemini Direct uses the API-key-backed gemini_api_key variant. The vertex_ai variant is retained for historical inspection only under RTIM-009. Their field types are in the MS-135 provider records table below.
  - ProviderCapabilityEpoch replacement rule is provider_id plus account_id plus credential_route_epoch_id plus capability_source plus epoch_started_at_ms; MS-124 and MS-127 references must merge into that identity instead of duplicating epochs.
  - fallback_chain[] items include model_id, provider_id, reason_code, priority, max_attempts, eligibility_filter_ref, and terminal_on_reason_codes[]; max_depth defaults to 3 and exhaustion emits fallback_exhausted.
  - Resolver examples include requested_model_id, requested_provider_id?, account_id?, capability_snapshot_ref, credential_route_epoch_id, resolved_model_id, fallback_used, clamp_reason?, and visibility_state.
  - Provider lifecycle states, transition triggers and the terminal removed state are defined in the MS-135 provider lifecycle table below.
  - Explicit provider Disable is offered from discovered, configured, healthy and degraded and changes eligibility for future work only; Remove is offered only from disabled, so removal always takes two steps (Jared, card TS-Q4, 2026-11-28).
  - EffortSettlementReceipt records requested_effort, effective_effort, clamp_reason, model_id, account_id, token_budget, cost_ceiling_microusd?, and settlement_reason.
  - ModelSelectionRouter applies account_entitlement as an eligibility gate and scores eligible provider/model candidates by capability_match, route_health, cost, latency, context_window, and user_preference with deterministic tie-break by configured priority then provider_id/model_id.
  - EntitlementQuotaSettlement, ProviderPolicyRuleset, ProviderMetadataReplayPolicy, and ProviderErrorEnvelope carry concrete fields for quota_state, policy_decision, replay_window_ms, HTTP/status/body_class/request_id/retryability, and redaction policy.
  - The two populated resolver record examples below MS-135 carry requested_model_id, resolved_model_id, fallback_used and visibility_state beside the emit-shape fields they equal, and a record whose MS-135 spelling differs from its emit-shape field is rejected with resolver_record_invalid.
  - model_lifecycle_state (active, deprecated, sunset_pending, sunset, removed) changes only along the MS-135 model lifecycle transition table, which is separate from the provider lifecycle above; each state maps to one dispatch rule and one visibility_state shown in the model picker.
  - EffortSettlementReceipt is the typed payload in the MS-135 table, with closed settlement_reason and clamp_reason values, and only settlement_reason honored may display as honored.
  - ModelSelectionRouter applies the MS-135 gates, integer 0-1000 factor scores, policy-adjusted integer weights summing to 100, and the highest total_score, so conflicting cost and latency inputs select the same winner in every implementation.
  - When ModelSelectionRouter returns no_eligible_candidate and the fallback_chain[] walk dispatches an entry, the resolver record names the first fallback_chain[] entry in priority order as the requested pair and the dispatched entry as the effective pair, sets fallback_used true and selection_reason.fallback_reason no_eligible_candidate, and records substitution_reason model_substituted exactly when the dispatched entry is not that first entry (DL-2606).
  - ModelSelectionRouterInput is the closed typed router input carrying the MS-128 inputs and pinned by selection_reason.router_input_ref. Example 3 below MS-135 shows each candidate's eligibility and weights, the exclusion reason for a failed gate, and factor_scores and total_score only for eligible candidates. An unknown price stays pickable and is shown as unknown.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py lint-contractrefs
  - python3 scripts/pm-audit-closure.py validate --audit-dir Plans/.audits/fable-20260706 --require-closure-matrix --require-effective-status --source-artifact residual_feature_contract_findings.jsonl
risk_class: fable_residual_models_contract_drift
reasoning_tier: high
context_scope: residual_feature_contract_cleanup
implementation_surfaces:
  - Plans/Models_System.md
  - Plans/Multi-Account.md
node_compile_hint:
  mode: residual_models_provider_capability_schema
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - fablereport.md:640
  - fablereport.md:642
  - fablereport.md:643
  - fablereport.md:644
  - fablereport.md:645
  - fablereport.md:646
  - fablereport.md:647
  - Plans/.audits/fable-20260706/buildability_repair_registry.jsonl
source_atom_ids: []
preserved_exact_tokens:
  - "Gemini"
  - "ProviderCapabilityEpoch"
  - "fallback_chain[]"
  - "fallback_exhausted"
  - "EffortSettlementReceipt"
  - "ModelSelectionRouter"
  - "EntitlementQuotaSettlement"
  - "ProviderPolicyRuleset"
  - "ProviderMetadataReplayPolicy"
  - "ProviderErrorEnvelope"
negative_constraints:
  - Do not reactivate platform_specs or platform_specs.rs as active capability authority.
  - Do not create provider adapter implementation, runtime certification evidence, WorkNodes, NodeSeeds, executable queues, implementation files, or production build tasks.
  - Do not close GUI behavior rows outside the named Models schema/default gaps.
owner_hints:
  - Plans/Models_System.md
  - Plans/Multi-Account.md
  - Plans/CLI_Bridged_Providers.md
```

**MS-135 provider records.** `?` marks an optional field.

RTIM-009 applies to the Gemini records below. `gemini_api_key` is the active Gemini Direct variant.
`vertex_ai` represents retired Google/Vertex credentials and quota lineage for historical inspection only.

ContractRef: ContractName:Plans/rewrite-tie-in-memo.md#RTIM-009

| Record | Field types |
| --- | --- |
| Gemini variant fields | `credential_kind` (string route-specific credential kind), `endpoint_base` (URL string), `capability_snapshot_ref` (string reference to the §10.4.3 snapshot). `quota_scope` is an object of `quota_scope_kind` (string code from the closed set `account_identity_kind` uses in §10.4.3: `account`, `team_or_organization`, `billing_entity`, `project` or `api_key`), `quota_scope_ref` (nonempty string reference to that identity) and `quota_bucket_ref?` (optional nonempty string reference to the bucket when the route splits buckets). Drafted from Plans/usage-feature.md, which states that quota identity may depend on the effective Google project context as well as the key itself and that plan-backed and API-billed buckets stay separate. |
| Historical `vertex_ai` fields | `project_id?` (string Google project ID) and `location?` (string Google location ID) preserve historical Google/Vertex metadata. |
| `ProviderCapabilityEpoch` replacement identity | `provider_id`, `account_id`, `credential_route_epoch_id` and `capability_source` are strings, and `epoch_started_at_ms` is an integer UTC epoch timestamp in milliseconds. |
| `fallback_chain[]` items | `model_id`, `provider_id`, `reason_code` and `eligibility_filter_ref` are strings, `priority` and `max_attempts` are integers, and `terminal_on_reason_codes[]` is an array of strings. `max_depth` is an integer. |
| `EntitlementQuotaSettlement` | `quota_state` is a string state code. MS-130 owns the settlement classifications. |
| `ProviderPolicyRuleset` | `policy_decision` is a string decision code under MS-131. |
| `ProviderMetadataReplayPolicy` | `replay_window_ms` is an integer duration in milliseconds. |
| `ProviderErrorEnvelope` | HTTP status, when observed, is an integer. `body_class` and `request_id` are strings, retryability is boolean, and redaction policy is a string policy reference. |

**MS-135 provider lifecycle.** `provider_lifecycle_state` is a string closed to `discovered`, `configured`,
`healthy`, `degraded`, `disabled` and `removed`. Discovery of a provider entry starts it in `discovered`.
Only `healthy` and `degraded` pass the router's provider health gate. `removed` is terminal for that entry.
The provider-level `Enable/Disable Provider` action in Multi-Account §9.2 (MA-039) changes eligibility for
future work only and preserves the provider's account/profile rows and saved defaults.

| From | To | Trigger |
| --- | --- | --- |
| `discovered` | `configured` | The entry's provider configuration is saved. |
| `discovered` | `disabled` | The provider is explicitly disabled. |
| `configured` | `healthy` | Route health verification succeeds. |
| `healthy` | `degraded` | Route health evidence reports degraded service. |
| `degraded` | `healthy` | Route health verification confirms recovery. |
| `configured` | `disabled` | The provider is explicitly disabled. |
| `healthy` | `disabled` | The provider is explicitly disabled. |
| `degraded` | `disabled` | The provider is explicitly disabled. |
| `disabled` | `configured` | The provider is explicitly re-enabled and a provider configuration is saved. |
| `disabled` | `discovered` | The provider is explicitly re-enabled and no provider configuration was ever saved (drafted). |
| `disabled` | `removed` | The disabled provider entry is removed. |

Re-enable never reuses route health evidence collected before the disable: per the table it lands the entry in `configured`, or in `discovered` when no configuration was ever saved, and neither state passes the router's health gate; only a fresh `Route health verification succeeds` observation moves it to `healthy`, and the earlier evidence stays historical and cannot stand in for that observation. A re-enabled entry therefore serves no routing until it re-verifies, and a failed re-verification leaves it in the state re-enable gave it rather than degraded on old evidence.

A first route health verification of a `configured` entry that reports degraded service has `provenance: gap` and `gap_note: the owner text names degraded only as evidence after healthy, so whether such an entry stays configured or moves to degraded is not stated`.

Disable is offered from every state except `disabled` and `removed`, a half-finished `discovered` entry
included. Remove is offered only on a `disabled` entry: a provider in `discovered`, `configured`, `healthy` or
`degraded` must be turned off first, so removal always takes two steps and a setup is hard to lose by accident
(Jared, card TS-Q4, 2026-11-28: "B. Turn off first, then remove"). The `removed` state remains terminal.

**MS-135 resolver record example (2026-11-25).** The resolver record is the shared record from "Resolver inputs and emit shape" above; that section stays the authority for its fields. The MS-135 spellings below carry exactly the same values under the names that fallback, clamp and picker consumers read. A record where an MS-135 spelling and its emit-shape field differ is invalid and is rejected with `resolver_record_invalid`.

| MS-135 field | Same value as | Type |
| --- | --- | --- |
| `requested_model_id` | `requested_model` | string |
| `requested_provider_id?` | `requested_platform` | string, omitted when no provider was requested |
| `account_id?` | `effective_account_id?` | string, omitted when the route has no account |
| `resolved_model_id` | `effective_model` | string |

Fields only MS-135 adds:

| Field | Type | Rule |
| --- | --- | --- |
| `capability_snapshot_ref` | string | Ref of the §10.4.3 capability snapshot the resolver read. |
| `credential_route_epoch_id` | string | The MA-067 credential route epoch the effective account used. |
| `fallback_used` | boolean | `true` only when `resolved_model_id` came from a `fallback_chain[]` entry instead of the precedence winner. |
| `clamp_reason?` | string, closed to these members of the `clamp/substitution` reason-code family ("Provider capability and cost gating" above): `effort_unsupported`, `effort_clamped`, `auth_family_capability_clamped`, `capability_unknown`, `instruction_projection_partial`, `skill_projection_partial` | Present only when a requested value was not applied exactly for a reason other than model fallback, with the family's meanings (`effort_clamped` = accepted but narrowed effort; `effort_unsupported` = the effort control is unsupported). The model-level family codes `model_unavailable`, `model_routed_by_provider` and `model_substituted` are never written here: a model fallback is `fallback_used = true`; when it replaced a requested model, its `model_substituted` code is `substitution_reason` and `selection_reason.fallback_reason` names the gate that model failed, or is `no_eligible_candidate` when the router found no winner (the `substitution_reason?` row below says when the code is recorded on that path). When more than one code applies, the first in this list is recorded and the others stay in the attempt's `EffortSettlementReceipt` and `skipped_persona_controls[]`. Why an effort was narrowed (model maximum, policy ceiling, budget, provider mapping) is the attempt's `EffortSettlementReceipt.clamp_reason`, not this field. |
| `substitution_reason?` | string, closed: `model_substituted` | Present exactly when `fallback_used = true` dispatched a model other than the requested one: a named model, the router's winner, or, after the router's `no_eligible_candidate` result, the first `fallback_chain[]` entry in `priority` order, which is then the requested pair ("MS-135 ModelSelectionRouter scoring" below; DL-2606). On that no-winner path it is omitted when the dispatched entry is that first entry, since the requested and effective pairs then name the same model, and recorded when a later entry was dispatched. It is the MS-103 `clamp/substitution` code that is explicit evidence of a requested/effective model difference caused by model fallback; `selection_reason.fallback_reason` stays the explanation of the failed gate (for example `model_not_dispatchable`), except on the no-winner path, where it is `no_eligible_candidate` and each skipped entry's failed gate is its `exclusion_reason` in `selection_reason.alternatives[]`. |
| `visibility_state` | string, closed: `visible`, `visible_with_notice`, `hidden_from_picker`, `history_only` | Derived from the effective model's `model_lifecycle_state` by the model lifecycle table below. |

Example 1, the run's own pick is honored:

```json
{
  "requested_platform": "claude-code",
  "effective_platform": "claude-code",
  "requested_model": "anthropic/claude-opus-4-6",
  "effective_model": "anthropic/claude-opus-4-6",
  "requested_variant": null,
  "effective_variant": null,
  "requested_auth_mode": "subscription",
  "effective_auth_mode": "subscription",
  "requested_account_id": "acct_work",
  "effective_account_id": "acct_work",
  "execution_role": "node_worker",
  "selection_reason": {
    "selected_provider": "claude-code",
    "selected_model": "anthropic/claude-opus-4-6",
    "precedence_tier": 1,
    "selection_source_key": "run_envelope_override",
    "work_context": { "server_id": "server-1", "execution_host_id": "host-1", "execution_environment_id": "env-1", "project_id": "project-1" },
    "alternatives": [],
    "selection_time_utc": "2026-11-25T15:04:05Z",
    "execution_unit_id": "node_0042"
  },
  "resolver_matrix_entry": "run_envelope_override",
  "worker_policy_display": "Opus 4.6, picked for this run",
  "skipped_persona_controls": [],
  "requested_model_id": "anthropic/claude-opus-4-6",
  "requested_provider_id": "claude-code",
  "account_id": "acct_work",
  "resolved_model_id": "anthropic/claude-opus-4-6",
  "capability_snapshot_ref": "capsnap://claude-code/claude-opus-4-6/rev-118",
  "credential_route_epoch_id": "cre_7f3a",
  "fallback_used": false,
  "visibility_state": "visible"
}
```

Example 2, the picked model is sunset, the first fallback runs, and effort is clamped:

```json
{
  "requested_platform": "codex",
  "effective_platform": "codex",
  "requested_model": "openai/gpt-5.2-codex",
  "effective_model": "openai/gpt-5.5-codex",
  "requested_variant": null,
  "effective_variant": null,
  "requested_auth_mode": "subscription",
  "effective_auth_mode": "subscription",
  "requested_account_id": "acct_team",
  "effective_account_id": "acct_team",
  "execution_role": "overseer",
  "selection_reason": {
    "selected_provider": "codex",
    "selected_model": "openai/gpt-5.5-codex",
    "precedence_tier": 5,
    "selection_source_key": "project_defaults_list",
    "work_context": { "server_id": "server-1", "execution_host_id": "host-1", "execution_environment_id": "env-1", "project_id": "project-1" },
    "fallback_reason": "model_not_dispatchable",
    "alternatives": [
      { "provider_id": "codex", "model_id": "openai/gpt-5.2-codex", "eligible": false, "exclusion_reason": "model_not_dispatchable" }
    ],
    "selection_time_utc": "2026-11-25T15:10:00Z",
    "execution_unit_id": "overseer_0007"
  },
  "resolver_matrix_entry": "project_defaults_list",
  "worker_policy_display": "GPT-5.5 Codex (GPT-5.2 Codex has ended)",
  "skipped_persona_controls": [],
  "requested_model_id": "openai/gpt-5.2-codex",
  "requested_provider_id": "codex",
  "account_id": "acct_team",
  "resolved_model_id": "openai/gpt-5.5-codex",
  "capability_snapshot_ref": "capsnap://codex/gpt-5.5-codex/rev-41",
  "credential_route_epoch_id": "cre_19bd",
  "fallback_used": true,
  "substitution_reason": "model_substituted",
  "clamp_reason": "effort_clamped",
  "visibility_state": "visible"
}
```

Open-string values in the examples (platform, model, account, auth mode, execution role, matrix entry) are illustrative; their vocabularies stay with their own owners.

**MS-135 model lifecycle transitions (2026-11-25).** `model_lifecycle_state` (§4.1, CV-144) is a catalog-entry state, separate from the provider lifecycle in the acceptance criteria above. A model is dispatchable only when its own state allows it and its provider's state is `healthy` or `degraded`. The allowed transitions are exactly these; every other transition is invalid. A failed or partial catalog refresh never changes `model_lifecycle_state`. Each transition records `from_state`, `to_state`, `trigger`, `evidence_ref` and `transitioned_at_utc`.

| From | To | Trigger |
| --- | --- | --- |
| `active` | `deprecated` | A successful catalog refresh or provider metadata marks the model deprecated; `deprecation_notice_ref?` is recorded. |
| `active` | `sunset_pending` | The provider announces an end date; `sunset_at_utc` and `replacement_model_id?` are recorded. |
| `deprecated` | `sunset_pending` | The provider announces an end date for a deprecated model. |
| `deprecated` | `active` | A later successful catalog refresh no longer marks the model deprecated. |
| `sunset_pending` | `deprecated` | The provider withdraws the end date but keeps the deprecation. |
| `sunset_pending` | `sunset` | `sunset_at_utc` passes. |
| `active`, `deprecated` or `sunset_pending` | `sunset` | The provider stops serving the model before any announced date: a dispatch returns the provider's model-not-found error and the next successful catalog refresh omits the model. |
| `sunset` | `removed` | The provider explicitly lists the model as removed, or two consecutive successful catalog refreshes at least 24 hours apart omit it. |

`removed` is terminal for that catalog entry. If a provider later lists the same model id again, PM creates a new catalog entry generation that starts in `active`; history keeps the removed generation and its receipts.

| `model_lifecycle_state` | New dispatch | `visibility_state` | Model picker shows |
| --- | --- | --- | --- |
| `active` | yes | `visible` | the model with no notice |
| `deprecated` | yes | `visible_with_notice` | the model with a "Deprecated" notice and `deprecation_notice_ref?` |
| `sunset_pending` | yes | `visible_with_notice` | the model with an "Ends {sunset_at_utc}" notice and `replacement_model_id?` |
| `sunset` | no, unless an explicit compatibility policy permits it (CV-144) | `hidden_from_picker` | nothing; a run that a compatibility policy lets use it shows "Ended" beside the model name |
| `removed` | no, unless an explicit compatibility policy permits it (CV-144) | `history_only` | nothing; history, receipts and migration lineage still show it |

**MS-135 EffortSettlementReceipt payload (2026-11-25).** One receipt is written for every provider attempt, and a fresh one for every model switch, compaction, resume or subagent spawn. Effort values are the provider/model-specific labels from the capability snapshot (for example `high`, `max` or `thinking`), never a generic ladder (MS-115).

| Field | Type | Rule |
| --- | --- | --- |
| `receipt_id` | string | Unique per receipt. |
| `attempt_id` | string | The provider attempt this settles. |
| `model_id` | string | Effective model of the attempt, as the canonical `provider_id/model_id` id (§1.1). |
| `account_id` | string or null | Effective account; null when the route has no account. |
| `capability_snapshot_ref` | string | Snapshot whose effort support was read. |
| `requested_effort` | string or null | The label requested for this run; null when none was requested. |
| `policy_effort` | string or null | The label after scope policy ceilings; null when no policy applied. |
| `effective_effort` | string or null | The label actually honored; null when the route has no effort control or the request was skipped. |
| `effective_wire_effort` | string or null | The exact provider-native value sent, such as `high` for `model_reasoning_effort`. |
| `provider_native_field` | string or null | The provider field it was sent in, such as `model_reasoning_effort` or `thinking`. |
| `display_label` | string | The label the GUI shows for the effective effort: the effort label, optionally followed by one space and one parenthesized notice such as `(Max not supported)`. |
| `settlement_reason` | string, closed: `honored`, `not_requested`, `clamped`, `transformed`, `skipped_unsupported`, `ignored_by_provider`, `blocked_by_policy`, `reset_on_continuation` | Outcome of the effort request for this attempt. |
| `clamp_reason` | string or null, closed: `model_max_effort`, `policy_ceiling`, `budget_limit`, `provider_mapping` | Required when `settlement_reason` is `clamped` or `transformed`; null otherwise. These values are the cause of the narrowing, not `clamp/substitution` family codes: the resolver record for the same attempt carries the family code, `effort_clamped` for `clamped`, and for `transformed` when the transform lowered the effort, and `effort_unsupported` for `skipped_unsupported`. |
| `fallback_reason` | string or null | When this attempt runs on a fallback model, the same value as the resolver record's `selection_reason.fallback_reason`, and the effort is settled again against the fallback model's capability snapshot; null when no fallback happened. |
| `reset_detection` | string, closed: `not_applicable`, `preserved`, `reset_detected` | `not_applicable` on the first attempt of a session lineage. On a model switch, compaction, resume, continuation or subagent spawn PM compares this attempt's effective effort with the previous receipt of the same lineage: `preserved` when the requested effort is still applied, `reset_detected` when the provider or harness dropped it back to a default. `reset_detected` requires `settlement_reason = reset_on_continuation`, and `reset_on_continuation` requires `reset_detected`. |
| `token_budget` | integer or null | Reasoning token budget sent; null when the route has none. |
| `cost_ceiling_microusd` | integer or null | Cost ceiling applied to the attempt; null when none. |
| `support_source` | string, closed: `documented`, `empirical`, `inferred` | Same meaning as §10.4.3 `source`. |
| `transform_version` | string | Version of the PM-owned effort transform used. |
| `first_response_latency_bucket` | string, closed: `under_1s`, `1s_to_10s`, `10s_to_60s`, `over_60s`, `no_first_response` | Time to the first token or reasoning item; a stall is `no_first_response`, never ordinary thinking time. |
| `display_mismatch` | boolean | `true` when the provider accepted the request but the GUI label differs from `effective_effort`. The comparison removes a trailing parenthesized notice from `display_label`, trims spaces and compares the rest with `effective_effort` ignoring ASCII case; `false` when they are equal or the provider did not accept the request. In the example below `High (Max not supported)` compares as `High`, which equals `high`, so `display_mismatch` is `false`. |
| `created_at_utc` | string (RFC 3339) | When the receipt was written. |

`settlement_reason = honored` requires `requested_effort` and `effective_effort` to be equal and non-null; only `honored` may be shown as honored. `not_requested` requires `requested_effort = null`. The field names follow MS-126's EffortSettlementReceipt list exactly (`requested_effort`, `policy_effort`, `effective_wire_effort`, `provider_native_field`, `display_label`, `support_source`, `transform_version`, `fallback_reason`, `reset_detection`, `first_response_latency_bucket`); `settlement_reason`, `clamp_reason` and the other fields above are added beside them, and none replaces an MS-126 field. The model-switch replay rule is the first sentence of this payload: a model switch writes a fresh receipt, settled against the new model's snapshot.

```json
{
  "receipt_id": "esr_0193",
  "attempt_id": "attempt_0007",
  "model_id": "moonshot/kimi-k2-thinking",
  "account_id": "acct_kimi",
  "capability_snapshot_ref": "capsnap://kimi/kimi-k2-thinking/rev-9",
  "requested_effort": "max",
  "policy_effort": "max",
  "effective_effort": "high",
  "effective_wire_effort": "high",
  "provider_native_field": "reasoning_effort",
  "display_label": "High (Max not supported)",
  "settlement_reason": "transformed",
  "clamp_reason": "provider_mapping",
  "fallback_reason": null,
  "reset_detection": "not_applicable",
  "token_budget": null,
  "cost_ceiling_microusd": 250000,
  "support_source": "documented",
  "transform_version": "effort-transform-3",
  "first_response_latency_bucket": "1s_to_10s",
  "display_mismatch": false,
  "created_at_utc": "2026-11-25T15:12:30Z"
}
```

**MS-135 ModelSelectionRouter scoring (2026-11-25).** The router never replaces a concrete model chosen by the precedence tiers in "Deterministic precedence by scope". It runs only when the winning tier names a routing policy instead of a model (an auto-selected default recorded in the resolver record, such as `/easiest`). A concrete pick that is not eligible goes to `fallback_chain[]` in `priority` order, not to the router. The router's result sets `resolver_matrix_entry = "model_selection_router"` and lists every candidate in `selection_reason.alternatives[]`. `resolver_matrix_entry` is the route label and not the winning source: the winning source is the routing policy that the winning tier named, pinned by the router input's `routing_policy_ref`, so `selection_source_key` records that policy key and two different policies routed through the same tier carry two different source keys.

Router input. Each routing decision reads one closed `ModelSelectionRouterInput` record, written before Step 1 and pinned in the resolver record by `selection_reason.router_input_ref`; it carries MS-128's inputs. All fields are required.

| Field | Type | Source and use |
| --- | --- | --- |
| `router_input_id` | string | Unique per routing decision; `selection_reason.router_input_ref` holds this value. |
| `routing_policy_ref` | string | The routing policy the winning precedence tier named, such as `/easiest`. |
| `execution_unit_id` | string | Same value as `selection_reason.execution_unit_id`. |
| `task_kind` | string | The execution unit's task kind, from its dispatch context; the vocabulary stays with the dispatching owner. |
| `risk_class` | string | The execution unit's risk class, from the same place and with the same vocabulary rule. |
| `context_size` | object `{estimated_input_tokens: integer, reserved_output_tokens: integer}` | The `context_window` gate and factor; "required tokens" below is their sum. |
| `modalities[]` | array of string, capability names from the §10.4.3 snapshot | Required modalities; `capability_match` gate. |
| `tool_need[]` | array of string, capability names from the §10.4.3 snapshot | Required tool capabilities; `capability_match` gate. |
| `verification_tier` | string or null | A capability the candidate's snapshot must list; null when the policy requires none; `capability_match` gate. |
| `preferred_capabilities[]` | array of string | Optional preferred capabilities; `capability_match` factor. |
| `cost_policy` | string, closed: `default`, `prefer_low_cost`, `ignore_cost` | Step 3. |
| `latency_policy` | string, closed: `default`, `prefer_low_latency`, `ignore_latency` | Step 3. |
| `preference_list[]` | ordered array of `{provider_id: string, model_id: string}` | `user_preference` factor. Here and in every `candidates[]`, `fallback_chain[]` and router `selection_reason.alternatives[]` entry, `provider_id` is the runtime platform and `model_id` is the canonical `provider_id/model_id` model id (§1.1, §1.2), which is what the requested and effective model fields copy. |
| `persona_cost_budget_microusd` | integer or null | `cost_budget` gate; null when no active Persona cost budget applies. |
| `candidates[]` | array of objects, one per provider/model pair the routing policy allows on an account the person can use (MS-128's provider availability) | Each has `provider_id` (string), `model_id` (string), `account_id` (string or null), `capability_snapshot_ref` (string), `account_route_state` (string, closed: `routable`, `hard_blocked`, `not_ready`, `no_account`; the Multi-Account selectable-unit state of the candidate's account when this input was written: `hard_blocked` while `hard_block = true` or a cooldown is active, `not_ready` while readiness is `needs_configuration` or `validation_required` or credentials are invalid or missing, `no_account` when `account_id` is null, otherwise `routable`), `quota_settlement_ref` (string or null: the latest EntitlementQuotaSettlement (MS-130) of the candidate's account, kept as the evidence behind `account_route_state`; null when the account has had no provider attempt yet or `account_id` is null), `provider_lifecycle_state` (string), `model_lifecycle_state` (string), `effective_context_window_tokens` (integer), `estimated_cost_microusd` (integer or null, null when the price is unknown), `expected_first_response_latency_ms` (integer or null) and `priority` (integer or null, null when unlisted). |
| `fallback_chain[]` | array of the `fallback_chain[]` items above | Step 4, only when no candidate is eligible. |

`task_kind` and `risk_class` never score. A routing policy states what a task kind and risk class need through `modalities[]`, `tool_need[]`, `verification_tier`, `preferred_capabilities[]`, `cost_policy` and `latency_policy`. Whether cost may weigh more for a low-risk task, and which `verification_tier` a verifier's or adjudicator's model must have, are therefore set by the policy and never relaxed by the router: a candidate without the required tier fails `capability_match` (MS-128). The router's winner is the requested pair of the resolver record (MS-128: router output is requested and effective): `requested_platform`, `requested_model` and the MS-135 `requested_model_id` and `requested_provider_id` hold the winner, and the effective fields differ from them only through the fallback and clamp rules above. When there is no winner (Step 4's `no_eligible_candidate`) and the `fallback_chain[]` walk dispatches an entry, the requested pair is the first `fallback_chain[]` entry in `priority` order: `requested_model` and `requested_model_id` hold its `model_id`, and `requested_platform` and `requested_provider_id` hold its `provider_id`. The effective fields and `resolved_model_id` hold the entry actually dispatched, `fallback_used = true`, and `selection_reason.fallback_reason = "no_eligible_candidate"` records that the auto-pick found no match (DL-2606). The routing policy stays auditable through `selection_reason.router_input_ref`.

Step 1, gates. A candidate that fails any gate is excluded and listed with `eligible = false` and one `exclusion_reason`, checked in this order:

| Gate | Passes when | `exclusion_reason` |
| --- | --- | --- |
| `capability_match` | The candidate provides every required capability of the request: modalities, tool need and verification tier. | `capability_missing` |
| `account_entitlement` | `account_route_state` is `routable` or `no_account`. Multi-Account owns that state (in Plans/Multi-Account.md: the §4.2 account record, the §5 cooldown and `/hard` no-fallback rules and the §4.6 hard-block rule); a settlement code changes it only this way: `quota_exhausted`, and a `rate_limited` that Multi-Account treats as severe, mark a cooldown, which keeps `hard_block = true` until revalidation after `cooldown_until`; `billing_inactive` and `subscription_mismatch` set `hard_block = true` until a successful revalidation; any other `rate_limited`, `cache_anomaly`, `provider_fault`, `pm_fault` and `unknown` never fail this gate. A null `quota_settlement_ref` passes on `account_route_state` alone; for an account with no provider attempt yet, that first attempt writes its first settlement. | `not_entitled` |
| `route_health` | The provider lifecycle state is `healthy` or `degraded`. | `route_unhealthy` |
| model lifecycle | `model_lifecycle_state` allows new dispatch by the table above. | `model_not_dispatchable` |
| `context_window` | `effective_context_window_tokens` is at least the request's estimated input tokens plus its reserved output tokens. | `context_too_small` |
| `cost_budget` | No active Persona cost budget applies, or the candidate's estimated request cost is unknown, or it is known and at most that budget in microusd ("Provider capability and cost gating", MS-102). A known estimate above the budget fails. | `over_cost_budget` |

The `cost_budget` gate is the hard "Cost gating" rule: an over-budget candidate is excluded before scoring, and no weight, `cost_policy` or `ignore_cost` setting can readmit it. The same gate is part of eligibility for a concrete pick and for every `fallback_chain[]` entry. An unknown estimate cannot be shown to exceed the budget, so it passes the gate and scores 0 on `cost` below. A candidate with an unknown price therefore stays pickable (DL-2604). Wherever the choice is shown, in its `selection_reason.alternatives[]` entry, the model picker and any settlement or receipt text, its price is shown as unknown (`cost_status` `unknown`, as in usage-feature GUI-USG-003), never as `$0.00`, as a known estimate or as within budget. MS-136's visible unknown-cost fail-closed state is this display rule: it refuses to show or total an unknown price as a known cost, and it does not exclude the candidate.

Step 2, factor scores. Each eligible candidate gets integer scores from 0 to 1000. `account_entitlement` and `cost_budget` are gates only and score nothing.

| Factor | Score |
| --- | --- |
| `capability_match` | `floor(1000 * satisfied / requested)` over the request's optional preferred capabilities; 1000 when none are requested. |
| `route_health` | 1000 for `healthy`, 500 for `degraded`. |
| `cost` | `floor(1000 * (max - c) / (max - min))` over the estimated request cost `c` in microusd. `min` and `max` are taken only over the eligible candidates whose estimate is known. A candidate whose estimate is unknown scores 0 and takes no part in `min` or `max`. When `max = min` (including exactly one known estimate) every candidate with a known estimate scores 1000. |
| `latency` | The same formula and the same known-only `min`/`max` domain over expected first-response latency in milliseconds; an unknown latency scores 0. |
| `context_window` | 1000 when the window is at least twice the required tokens, otherwise 500. |
| `user_preference` | For the router policy's ordered preference list of length `n`, rank `r` (0-based) scores `floor(1000 * (n - r) / n)`; unlisted candidates and an empty list score 0. |

Step 3, weights. Weights are integer percentages that always sum to 100. The default is `capability_match` 30, `route_health` 20, `user_preference` 20, `cost` 15, `latency` 10, `context_window` 5. `cost_policy = prefer_low_cost` moves 10 points from `user_preference` to `cost`; `cost_policy = ignore_cost` moves all `cost` points to `capability_match`. `latency_policy = prefer_low_latency` moves 10 points from `user_preference` to `latency`; `latency_policy = ignore_latency` moves all `latency` points to `capability_match`. No weight goes below 0.

Step 4, choice. `total_score = sum(weight * factor_score)`, an integer from 0 to 100000. The highest `total_score` wins. A tie is broken by lower configured `priority` (unlisted candidates take 2147483647), then `provider_id`, then `model_id`, both in ascending UTF-8 byte order. When no candidate is eligible the router returns `no_eligible_candidate`, the resolver walks `fallback_chain[]` up to `max_depth`, and exhaustion emits `fallback_exhausted`. A walk that dispatches an entry writes the resolver record by the no-winner rule above: the requested pair is the first `fallback_chain[]` entry in `priority` order, the effective pair is the entry dispatched, `fallback_used = true` and `selection_reason.fallback_reason = "no_eligible_candidate"`. Each entry the walk skipped is listed in `selection_reason.alternatives[]` with `eligible = false` and the `exclusion_reason` of the gate it failed, as in Example 2, and `substitution_reason = "model_substituted"` is recorded exactly when the dispatched entry is not that first entry (DL-2606). When any candidate or fallback was excluded with `over_cost_budget`, that exhaustion also emits the MS-102 cost-budget concern with cheaper alternatives or escalation. Cost, latency, capability and quota inputs are read from refs pinned in the resolver record, so the same inputs always select the same winner.

Each `selection_reason.alternatives[]` entry from the router has `provider_id` (string, the runtime platform), `model_id` (string, the canonical model id), `eligible` (boolean), `exclusion_reason?` (one of the six gate codes), `estimated_cost_microusd` (integer or null; null when the price is unknown, and the GUI then shows the price as unknown, never `$0.00`), `factor_scores?` (object with the six integer factor scores), `weights` (object with the six integer weights), `total_score?` (integer) and `priority` (integer).

Example 3, a routing policy picks the model. Input (abridged to the fields that change the result; the fields not shown are present as the table above requires):

```json
{
  "router_input_id": "rti_0311",
  "routing_policy_ref": "/easiest",
  "execution_unit_id": "node_0101",
  "task_kind": "summarize",
  "risk_class": "low",
  "context_size": { "estimated_input_tokens": 60000, "reserved_output_tokens": 8000 },
  "preferred_capabilities": ["structured_output", "long_context"],
  "cost_policy": "prefer_low_cost",
  "latency_policy": "default",
  "preference_list": [
    { "provider_id": "claude-code", "model_id": "anthropic/claude-sonnet-4-6" },
    { "provider_id": "codex", "model_id": "openai/gpt-5.5-codex" }
  ],
  "persona_cost_budget_microusd": 200000,
  "candidates": [
    { "provider_id": "claude-code", "model_id": "anthropic/claude-sonnet-4-6", "provider_lifecycle_state": "healthy", "effective_context_window_tokens": 200000, "estimated_cost_microusd": 120000, "expected_first_response_latency_ms": 2000, "priority": 1 },
    { "provider_id": "codex", "model_id": "openai/gpt-5.5-codex", "provider_lifecycle_state": "degraded", "effective_context_window_tokens": 128000, "estimated_cost_microusd": 80000, "expected_first_response_latency_ms": 4000, "priority": 2 },
    { "provider_id": "gemini", "model_id": "google/gemini-3-pro", "provider_lifecycle_state": "healthy", "effective_context_window_tokens": 1000000, "estimated_cost_microusd": null, "expected_first_response_latency_ms": null, "priority": null },
    { "provider_id": "claude-code", "model_id": "anthropic/claude-opus-4-6", "provider_lifecycle_state": "healthy", "effective_context_window_tokens": 200000, "estimated_cost_microusd": 450000, "expected_first_response_latency_ms": 3000, "priority": 3 }
  ]
}
```

Every candidate passes `capability_match`, `account_entitlement`, `route_health`, model lifecycle and `context_window` (required tokens 68000). `anthropic/claude-opus-4-6` fails `cost_budget` (450000 > 200000) and is excluded. `google/gemini-3-pro` has an unknown price, so it passes `cost_budget` and stays pickable (DL-2604). Of the preferred capabilities, `anthropic/claude-sonnet-4-6` and `google/gemini-3-pro` have both and `openai/gpt-5.5-codex` has one. `prefer_low_cost` moves 10 points from `user_preference` to `cost`, giving weights `capability_match` 30, `route_health` 20, `user_preference` 10, `cost` 25, `latency` 10, `context_window` 5. The known costs are 120000 and 80000 and the known latencies 2000 and 4000, so `min` and `max` come from those two candidates only. `anthropic/claude-sonnet-4-6` wins with 75000. The resolver record's `selection_reason` (other fields as in Examples 1 and 2):

```json
{
  "selected_provider": "claude-code",
  "selected_model": "anthropic/claude-sonnet-4-6",
  "precedence_tier": 2,
  "selection_source_key": "/easiest",
  "work_context": { "server_id": "server-1", "execution_host_id": "host-1", "execution_environment_id": "env-1", "project_id": "project-1" },
  "router_input_ref": "rti_0311",
  "alternatives": [
    { "provider_id": "claude-code", "model_id": "anthropic/claude-sonnet-4-6", "eligible": true, "estimated_cost_microusd": 120000,
      "factor_scores": { "capability_match": 1000, "route_health": 1000, "user_preference": 1000, "cost": 0, "latency": 1000, "context_window": 1000 },
      "weights": { "capability_match": 30, "route_health": 20, "user_preference": 10, "cost": 25, "latency": 10, "context_window": 5 },
      "total_score": 75000, "priority": 1 },
    { "provider_id": "codex", "model_id": "openai/gpt-5.5-codex", "eligible": true, "estimated_cost_microusd": 80000,
      "factor_scores": { "capability_match": 500, "route_health": 500, "user_preference": 500, "cost": 1000, "latency": 0, "context_window": 500 },
      "weights": { "capability_match": 30, "route_health": 20, "user_preference": 10, "cost": 25, "latency": 10, "context_window": 5 },
      "total_score": 57500, "priority": 2 },
    { "provider_id": "gemini", "model_id": "google/gemini-3-pro", "eligible": true, "estimated_cost_microusd": null,
      "factor_scores": { "capability_match": 1000, "route_health": 1000, "user_preference": 0, "cost": 0, "latency": 0, "context_window": 1000 },
      "weights": { "capability_match": 30, "route_health": 20, "user_preference": 10, "cost": 25, "latency": 10, "context_window": 5 },
      "total_score": 55000, "priority": 2147483647 },
    { "provider_id": "claude-code", "model_id": "anthropic/claude-opus-4-6", "eligible": false, "exclusion_reason": "over_cost_budget", "estimated_cost_microusd": 450000,
      "weights": { "capability_match": 30, "route_health": 20, "user_preference": 10, "cost": 25, "latency": 10, "context_window": 5 },
      "priority": 3 }
  ],
  "selection_time_utc": "2026-11-26T14:20:00Z",
  "execution_unit_id": "node_0101"
}
```

The same record has `resolver_matrix_entry = "model_selection_router"` with `selection_source_key` `/easiest`, the routing policy the pinned router input names, `requested_platform` and `effective_platform` `claude-code`, `requested_model`, `effective_model`, `requested_model_id` and `resolved_model_id` `anthropic/claude-sonnet-4-6`, and `fallback_used = false`. Wherever this choice is shown, `google/gemini-3-pro`'s price reads as unknown, never `$0.00` or within budget.

## Usage GUI Propagation Addendum - 2026-07-09

This addendum binds model capability rows to UsageRecord/provider authority displays. It creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

### MS-136 - Model Capability Usage Signal Display Contract

```yaml
plan_unit_id: MS-136
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Model rows and model-picker/provider-capability details may show usage-adjacent information only when it is backed by UsageRecord, ProviderCapabilityEpoch, CredentialRouteEpoch, or explicit provider route evidence. They display requested and effective provider route identity, account/profile refs, source_class, source_confidence, source_authority, quota/credit availability, cost_status, pricing snapshot/custom price row refs, and projection freshness. Antigravity public model rows keep provider_id `antigravity_cli` and route `agy`; missing stats, usage, quota, or credits render unavailable/unknown/not_exposed states, while G1 credits remain separate credit metadata and never become model token/cost/quota capacity.
gui_related: true
gui_classification_reason: Model picker and model/provider rows are visible GUI surfaces.
depends_on: [MS-134, MS-135, MA-069, UF-087, CBP-027]
unblocks: []
acceptance_criteria:
  - Model rows preserve requested/effective provider route identity and never infer Usage authority from model_id alone.
  - Usage-adjacent model rows display source_class, source_confidence, source_authority, quota_state, credits_state, cost_status, and projection_freshness.
  - Antigravity model fixtures show `antigravity_cli`/`agy`, stats unavailable, usage unknown, quota not exposed, credits not exposed, disabled bucket, and G1 credits as separate state.
  - Custom-provider rows surface price row refs before estimated cost is displayed, and unknown-cost fail-closed state is visible.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
  - future model usage display fixture suite
risk_class: model_usage_authority_drift
reasoning_tier: high
context_scope: model_usage_signal_display
implementation_surfaces:
  - Plans/Models_System.md
  - Plans/Multi-Account.md
  - Plans/usage-feature.md
node_compile_hint:
  mode: model_usage_signal_display_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Models_System.md:293-310"
  - Plans/Models_System.md#MS-129
  - Plans/Models_System.md#MS-130
  - "Plans/Multi-Account.md:421-532"
  - "Plans/CLI_Bridged_Providers.md:1429-1510"
  - "uploaded:pi-main/packages/coding-agent/docs/custom-provider.md:164-233"
  - "uploaded:zero-main/internal/modelregistry/cost.go:38-119"
  - "uploaded:antigravity-cli-main/CHANGELOG.md:122-136"
preserved_exact_tokens:
  - ProviderCapabilityEpoch
  - CredentialRouteEpoch
  - source_confidence
  - custom_provider_price_row_ref
  - antigravity_cli
  - agy
  - G1 credits
negative_constraints:
  - Do not infer quota, credits, usage, or cost from model names or availability alone.
  - Do not treat G1 credits as model context, token usage, cost, quota, or provider_total.
  - Do not reactivate platform_specs or platform_specs.rs as usage authority.
owner_hints:
  - Plans/Models_System.md
  - Plans/Multi-Account.md
  - Plans/usage-feature.md
```


## `run.started` Models owner join

Status: `STATICALLY_MATERIALIZED`; provider/model resolution is `NOT_EXECUTABLE_UNDER_THIS_TRANSACTION`.

The v2 event and its immutable `pm.requested_effective_runtime@1.0.0` record require non-empty `requested_platform`, `effective_platform`, `requested_model`, and `effective_model`. Models owns the concrete runtime-platform pair and canonical model IDs in `provider_id/model_id` form. The model vendor namespace need not equal the concrete runtime platform; the immutable `models_resolution_ref` must prove the mapping.

Unequal platform/model pairs are valid only with historically resolvable Models fallback/substitution/capability/policy evidence and deterministic precedence. Display labels, string-prefix inference, unknown IDs, unsupported effective models, retired `platform_specs`, or current-catalog replay reconstruction are forbidden. `provider_policy_snapshot` may supply typed platform-capability evidence but its provider/model enum remains distinct from the platform-capability evaluation enum.

## Remaining Runtime Canon Closure Addendum (2026-08-14)

### MS-137 - Requested Effective Route And Capability Evidence Layers

```yaml
plan_unit_id: MS-137
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Every provider dispatch preserves independently the requested provider/model/route/account binding, the effective binding, resolver evidence, and a typed reason for every difference including null-to-selected default resolution; capability support is layered evidence from catalog declaration, exact adapter/runtime observation, policy, installation/readiness, and request-time admission, and no one layer alone proves dispatchability.
gui_related: false
depends_on: [MS-121, MA-070, SIR-003, SIR-009]
unblocks: []
acceptance_criteria:
  - PROV-017 required bindings reject silent substitution; preferred and none use Multi-Account-owned fallback semantics with resolver evidence.
  - PROV-022 distinguishes declared, installed, authenticated, runtime-observed, policy-available, and request-admitted capability evidence.
  - Unknown, stale, conflicting, or partial evidence never becomes supported or ready by inference.
validation_surfaces: [requested-effective route fixtures, capability evidence-layer negative fixtures]
risk_class: provider_route_or_capability_false_readiness
reasoning_tier: high
context_scope: provider_route_and_capability_evidence
implementation_surfaces: [Plans/Models_System.md, Plans/Multi-Account.md, Plans/Shared_Integration_Runtime.md]
node_compile_hint: {mode: provider_route_capability_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/ACCOUNTABILITY_MATRIX.json#PROV-017
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/ACCOUNTABILITY_MATRIX.json#PROV-022
negative_constraints: [Do not silently substitute a required route or account., Do not infer readiness from one evidence layer.]
```

## Additive Correction v4 — Requested Versus Effective, And No Silent Fallback (2026-09-03)

This owner **consumes** the correction's routing truth (`PART-003`, `PART-021..022`, `PART-024`,
`PSCHED-007`, `SMSG-011`).

- A participant slot always carries both requested and effective identity. When they differ, the
  difference is disclosed with its reason. An unavailable or failed participant is never silently
  replaced, and the original label is never retained while another model runs.
- A model unavailable **before** a workflow Start blocks Start or requires explicit replacement
  in the modal. Configuration alone never creates a failed runtime participant and never claims a
  provider attempt occurred.
- Repeated Review slots on the same model still resolve to independent fresh sessions with
  distinct attempt IDs; they are never collapsed into one route. Where an adapter cannot
  guarantee freshness, parallelism, or isolation, the constrained control tier is disclosed
  before Start and again in the final artifact.
- At scheduled dispatch, provider, model, or account unavailability follows the stored fallback
  policy. Absent an explicit stored fallback the work is `Held` or `Failed` rather than
  substituted, and no hidden modal opens.
- For a scheduled message, an explicit model or account selection never silently falls back.
  `Default` may re-resolve only under its recorded resolver policy, and the dispatch result
  records the route that actually ran.

## Continuity Capability Snapshot Addendum (2026-09-05)

Packet `PM-WNC-2026-09-05-v1`. Fresh-window sizing consumes the existing capability snapshot, not new fields: `effective_context_window_tokens`, `max_input_tokens`, `max_output_tokens`, and the model-owned pressure defaults (`pressure_start_pct = 70`, `pressure_aggressive_pct = 85`) feed the pipeline's checkpoint reserve and admission checks with current post-assembly estimates and provider counting semantics (no double-counted output reserve, no second contingency pool). Capability facts stay route/model/account/version-specific with provenance and staleness states; on a model or account change mid-task, the new snapshot is resolved before reconstruction so mandatory state is preserved and optional notes/history narrow first. No provider support, authentication, installation, or billing policy changes under this packet.

```yaml
plan_unit_id: MS-138
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Fresh-window transition and checkpoint-reserve sizing consume the existing model capability snapshot (effective_context_window_tokens, max_input_tokens, max_output_tokens, pressure defaults) with provenance/staleness states, per route/model/account/version. A model or account change resolves the new snapshot before reconstruction; mandatory state is preserved and optional material narrows first. No new provider policy, tier rule, or preview flag is introduced by the continuity work.
gui_related: false
gui_classification_reason: Capability snapshot semantics are model-system behavior, not GUI work.
depends_on: [MS-137, PP-086]
unblocks: []
acceptance_criteria:
  - A smaller continuation window uses its actual capability/account snapshot and estimator semantics.
  - Capabilities stay route/model/account/version-specific with recorded provenance.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: stale_capability_use
reasoning_tier: standard
context_scope: models_system
implementation_surfaces: [Plans/Models_System.md, Plans/Prompt_Pipeline.md, Plans/CLI_Bridged_Providers.md]
node_compile_hint: {mode: model_contract_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_packet:PM-WNC-2026-09-05-v1:WNC-C04
  - source_packet:PM-WNC-2026-09-05-v1:WNC-P04
  - source_packet:PM-WNC-2026-09-05-v1:WNC-A29
preserved_exact_tokens: ["effective_context_window_tokens", "pressure_start_pct", "capability_snapshot_id"]
negative_constraints:
  - Do not size transitions from a stale or provider-name-guessed snapshot.
  - Do not add provider configuration scope creep.
owner_hints: [Plans/Models_System.md, Plans/Prompt_Pipeline.md]
```

ContractRef: ContractName:Plans/Models_System.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/CLI_Bridged_Providers.md

### MS-139 - Original complete Models activation resolution custody

MS-139 defines original Models output custody for the accepted WorkNode activation route through CV-349, SP-308 and EP-117. `models.resolve_plans_to_code_role.v1` remains the actual semantic resolver. `models_plans_to_code_resolution_receipt` stores its complete unchanged eight-field model_resolution_receipt: receipt_id, requested_lane, requested_model_profile, effective_model_profile, fallback_used, fallback_reason, capability_checks and the complete handoff. No effective-model projection, Settings snapshot, capture digest or fabricated output replaces this receipt.

The complete original request is bound through its authentic original source and full canonical request hash. Every work_type, GUI/frontend flag, effort_class, capability_lane, context/risk/reasoning/test input and complete model_routing survives. The actual original Models operation independently owns provider/account/effort/variant/fallback disposition and its genuine configuration/policy/capability sources. The eight-field handoff receipt is a complete defined semantic output; it is not the entire broader native provider/account authority graph. Neither a copied receipt nor a schema-valid requested_effective_runtime snapshot manufactures those independent original sources.

`owner.storage.activation_operational_custody.publish.v1` joins the actual resolver’s original output transaction to the complete ModelsPhysical and operational OriginPhysical under SP-308. The original output identity/revision, operation/transaction, scope, occurrence and complete input/output digests must agree with the actual resolver and original request. The durable output precedes its independent live capture and dependent activation source/origin in the acyclic publication order. It cannot include a future capture hash or activation-origin hash as its own prior authorization.

`models.storage.capture_role_resolution.v1` is the exact original capture publisher; workflow_models_request_live_origin.issuer_method retains that capture method while original_source_method remains models.resolve_plans_to_code_role.v1. The paired request-set capture uses goal_runtime.storage.capture_activation_request_set.v1 with original_source_method=goal_runtime.executor.decide_activation_request_set.v1. These are separate original operations/roles even when a real owner joins them into one admitted transaction. A producer registry cannot replace an origin issuer with its source owner or let a capture issuer claim to have resolved the model.

`owner.models_plans_to_code_resolution_receipt.read_original.v1` uses the whole ModelsReadRequest/ModelsReadResult from operational-custody.v2. Its available arm returns the complete actual original input, whole source/origin and all original request/output identity; missing, stale, corrupt, foreign or unavailable original source returns its exact unavailable arm. The full ModelsDurableInputBinding retains the unchanged original capture provenance plus the actual durable source/origin. `original_durable_custody` explicitly selects this route; it neither changes the old live source_mode nor reacquires a disposed live lease. Retained metadata audit discloses only genuine surviving capture/origin metadata under current policy, with no full input or action authority.

The complete original Models collection in CurrentMaterializeArgument preserves every corresponding ProvisioningReceipt.model_resolution_receipts member. Match each original capture to the exact original source position, full accepted request applicability, source/origin and request digest. Require exact membership with no duplicate, omitted or foreign receipt; an empty collection is permitted only for an actual original provisioning branch with no Models member and valid original admission. Failed reader or unresolved request applicability is not an empty branch. WorkNode.model is the entire same A4 Models metadata object selected by that original source; the durable collection supplies its full eight-field receipt. The native owner independently derives and validates both whole values after helpers.

When a real native runtime identity already exists, requested_effective_runtime_source selects the complete existing 34-field requested_effective_runtime value with its exact key, codec, RP-RUNTIME-365D policy and reference floor. It is never a substitute for the receipt and is not extended with fallback_reason or other receipt fields. Genuine pre-dispatch/pre-Goal resolution does not fabricate a run, Attempt, Goal, dummy WorkNodeRequest or runtime snapshot. The original host Stop and actual OriginalPreGoalGuard remain mandatory. Actual bound materialization instead uses GRS-077’s complete current Goal/binding authority; a pre-Goal branch cannot excuse that later check.

This selected activation WorkNode route adds no fake request for compiler-only Models roles. It adds no new provider routing, model tier, account/effort policy, fallback rule, variant, billing, capability flag, public command or Settings behavior. Current original provider/account/model/capability facts required for execution must be revalidated by their actual owners; the original resolution receipt proves what its original operation resolved and does not prove current availability. Recovery returns the same genuine receipt and original dependencies, never a new resolution to repair missing old evidence.

The receipt’s full canonical strings and fallback explanation remain original receipt authority under SP-308’s existing indefinite class. Separate prompt/provider-response/body/capability/runtime sources retain their own owner lifetimes, access/deletion/hold and backup policies; a receipt reference does not extend them. BRS-024 includes exactly the original dependency closure needed for a claimed recovery/action, preserves newer current truth and leaves a missing required source unavailable. Restored receipt custody never recreates Models native capabilities.

Every independently callable original issuer, capture participant, head/artifact writer, Storage publisher, live/current/durable/retained reader, recovery reader and replay responder must enforce both native boundaries itself. Before its first returning helper it authenticates the complete actual operation, registered owner and epoch, native Storage/root/backend identity, whole original source values and beforeimages, current permissions, effective Stop/cancellation, writer/registration generations, deletion/tombstone/hold and coherent recovery state. It independently derives every complete permissible candidate and return from those sources. Caller-selected method, schema, family, codec, source mode, operation ID, owner string or serialized lease cannot establish that authority.

After all returning parsers, builders, codecs, copies, resolvers, validators, comparison helpers and currentness reads, the same original participant independently rechecks the whole authentic source/preimage set, actual native fences and entire candidate. A publisher checks its complete pending transaction union, including preserved/unrelated members; the outer joint publisher independently checks the complete joined union as well. One final pure predicate has no returning helper, asynchronous callback, logger or mutable gap before that participant’s commit or passive disclosure. A lower entry never inherits authority merely because its caller checked. Whole original readback with its own independent final predicate precedes dependent release. A later refusal preserves every genuine prior effect and never repairs a missing source by replaying its producer.

This unit establishes a canonical source contract and the required original-owner placements. Native installation and capability authentication, original source execution, all-writer exclusion, exact codec execution, redb atomicity/fsync/crash behavior, retained/current replay and coherent backup/restore remain NOT_RUN. Schema/source checks do not establish those properties. No WorkNode, NodeSeed, executable queue, runtime launch, PNC-019 enablement, readiness admission, event-depth pass, Step 9 campaign result, global D05 closure or governance seal follows from this adoption.

```yaml
plan_unit_id: MS-139
unit_type: schema_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: Original complete Models activation resolution custody. Original Models custody preserves all eight
  receipt fields and full original request applicability without replacing broader native provider/account/configuration/capability
  authority.
gui_related: false
gui_classification_reason: Defines original source, owner, storage and verification semantics without a visual surface.
split_recommended: false
depends_on:
- MS-138
- CV-349
- SP-308
unblocks: []
acceptance_criteria:
- Original Models custody preserves all eight receipt fields and full original request applicability without replacing
  broader native provider/account/configuration/capability authority.
- The semantic resolver, capture publisher, original origin and durable reader retain their distinct exact methods
  and whole source/operation identity.
- Materialization preserves the complete corresponding Models collection and whole WorkNode metadata, with exact
  membership and unavailable-source refusal.
- Existing requested_effective_runtime and all referenced source lifetimes remain unchanged; no dummy runtime/request,
  replayed resolution or new provider policy is introduced.
validation_surfaces:
- Plans/workflow_activation_contracts/schemas/operational-custody.v2.schema.json
- Plans/workflow_activation_contracts/schemas/models-request-live.v1.schema.json
- Plans/workflow_activation_contracts/methods.json
- Plans/workflow_activation_contracts/schemas/current-materialization.v1.schema.json
- Plans/requested_effective_runtime.schema.json
risk_class: workflow_activation_original_source_or_lifetime_drift
reasoning_tier: high
context_scope: ms_139_activation_original_custody
implementation_surfaces:
- Plans/Models_System.md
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

ContractRef: ContractName:Plans/workflow_activation_contracts/schemas/operational-custody.v2.schema.json, ContractName:Plans/workflow_activation_contracts/schemas/models-request-live.v1.schema.json, ContractName:Plans/workflow_activation_contracts/methods.json, ContractName:Plans/workflow_activation_contracts/schemas/current-materialization.v1.schema.json, ContractName:Plans/requested_effective_runtime.schema.json


### MS-199 - Event Authority model.catalog_refreshed 1.0.0 — newly authored owner contract under DL-045.

```yaml
plan_unit_id: MS-199
unit_type: event_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: 'model.catalog_refreshed 1.0.0 — newly authored owner contract under DL-045.

  Prepared without admission. Exact payload is Plans/event_payloads/model_catalog_refreshed.schema.json (pm.event_payload.model_catalog_refreshed.v1);
  no sibling or legacy spelling is admitted. Scope is application_or_project; project_id is a real immutable Project
  ID or, only for application scope, null; never an empty or sentinel Project. Payload project_id equals the envelope
  join. Existing CV-365 scope rules remain mandatory. Optional envelope lineage comes from the original operation,
  never ambient focus. Schema-only validity is insufficient.

  Producer: shared model capability resolver refresh completion adapter. Capture completion of cmd.model.refresh,
  or the already specified automatic refresh, after the resolver publishes its exact catalog revision and provider
  status refs. A partial refresh remains partial in those status refs; stale cached entries never imply provider
  readiness. Failure before a new revision publishes emits no completion.

  Freeze operation_id from fresh entropy in the original owning operation before its effect; preserve it and all
  source facts on retry/restart. Freeze the completion payload after owner success, before append. If the original
  operation cannot durably retain its intent/result, publication fails closed: never rerun the effect to reconstruct
  evidence. This contract creates no independent operation journal or stored value. The owner retains its existing
  intent/result and source refs under its existing storage contract.

  Adopt SP-286 first-AppendReceipt custody and CV-339 full-value v2 successor by name, including SP-336/SP-347 current
  group-commit rules. Validate admission before append; absent membership, unresolved retention or unavailable source
  custody prevents activation. Referenced bodies commit under SP-337 before append. The first original AppendReceipt
  is exposed only after the durable group frame; terminal event success publication follows that receipt. Lost acknowledgement
  returns that original full stored result and receipt, never a second effect or new receipt; equal identity with
  different semantic digest is a conflict, not a retry.

  Identity digest is SHA-256 of UTF-8 compact JSON array ["model.catalog_refreshed", "1.0.0", storage_instance_id,
  payload.project_id, payload.operation_id], with ensure_ascii=false, no whitespace and array order preserved. event_id="evt_"+digest;
  Project idempotency_key="model.catalog_refreshed:"+digest; application idempotency_key=application@1:{hex(server_id)}:{hex(owner_operation_id)}
  exactly under CV-366. For model.catalog_refreshed, server_id is the actual Server identity durably frozen by its
  original shared model capability resolver refresh completion adapter; owner_operation_id is that same original
  payload.operation_id. Encode each complete exact UTF-8 byte string as lowercase hexadecimal without hashing, trimming
  or normalization; absent original Server identity refuses publication. Never take Server identity from the retrying
  Client, current focus or storage_instance_id; family_revision=1.0.0, replay_policy=dedupe_by_idempotency_key,
  redaction_profile=secret_refs_only. Use Contracts_V0.md#EventRecord for the closed envelope, not a local field
  list. Envelope occurred_at_utc equals payload.completed_at_utc byte-for-byte from the original Models manual or
  automatic catalog refresh; retry time is forbidden. Storage alone assigns sequence_id, observed_at_utc and persisted_at_utc.
  Full producer semantic digest uses EventRecord and CV-339, not only the identity tuple.

  Exact envelope joins for model.catalog_refreshed: actor_ref is the non-empty non-secret actor reference retained
  by the original Models manual or automatic catalog refresh: the accepted cmd.model.refresh actor for a manual
  refresh, or the actual resolver service actor for an automatic refresh. correlation_id is the non-empty correlation_id
  frozen by that same original owner operation; payload.operation_id equals its immutable operation_id. Never synthesize
  either required value as null. Scope/project and the entire frozen payload must equal that original operation
  result. The published original Models revision must join model_catalog_revision, provider_status_refs, provider_id
  and account_id exactly. Other nullable EventRecord lineage, account, causal and upstream-sequence joins copy the
  retained original operation facts, including required-present nulls only when that original has no such join;
  they are never populated from ambient focus. For model.catalog_refreshed, measure the exact uncompressed canonical
  MessagePack logical body bytes under Case L-2. At most 16 KiB stays inline with payload_ref=null. Above 16 KiB,
  SP-337 owns the pack bytes/index: payload={} and payload_ref is UTF-8 compact JSON with lexicographically sorted
  keys {"blake3_id":<lowercase BLAKE3 of those exact bytes>,"byte_size":<exact uncompressed byte count>,"media_type":"application/msgpack"},
  no whitespace. This newly authored owner binding preserves EventRecord''s existing string ref type and the same
  exact closed logical payload schema after authorized resolution. In external mode every payload field join and
  identity recipe in this unit refers to that resolved logical body; the stored inline map stays empty. Freeze body,
  descriptor and representation before append; pack bytes and index must be durable before receipt issuance. Reject
  oversized inline bodies, inline/base64 duplicates, missing or uncommitted pack/index, changed bytes/id/size/media
  type, unavailable permission/deletion/hold/source, and substituted refs. Do not hash payload-store bytes with
  SHA-256; CV-339 semantic/full-value domains remain unchanged. Resolved logical payload joins the complete original
  result; immutable replay returns the original stored representation and receipt. New-native migration fields are
  null. Freeze all these producer values before append and resolve the complete original EventRecord through storage.first_append_receipt.resolve_full_value.v1
  on receipt-dependent recovery. Required non-null fields retain their schema-required types.

  Operating consumer reader.models.catalog_refresh@1.0.0 uses reader.storage.event_record_index@1.0.0 and projector.storage.event_record_index@1.0.0,
  explicitly adopting SP-278. It reads this exact event_type/revision/scope only after the complete CURRENT-selected
  global frontier is verified. Its checkpoint is the existing checkpoints key event_record_index_checkpoint.v1:{storage_instance_id},
  value Plans/event_record_index_checkpoint.schema.json#/$defs/checkpoint; no family-specific persisted cursor or
  projection is introduced. Generic rows and frontier advance atomically by the existing SP-278 CAS; a failed CAS
  preserves the old publication and is retried from a fresh snapshot. Operating reads are passive with no durable
  progress, so their own checkpoint is explicitly none. Each read uses the exact live ten-field read_token in one
  real redb snapshot; any stored read token must instead be the nine-field DL-076 durable token with redb_snapshot_id
  removed, never a persisted snapshot identity. Rebuild uses original retained seglog through SP-278, preserving
  identity and no side effects. Unauthorized, deleted, unsupported, stale or unresolved source reads return unavailable;
  they cannot produce empty-success evidence.

  Profile rationale for model.catalog_refreshed: provider status bodies and sensitive provider/account details remain
  behind authorized refs; account_id is an opaque Models identifier, never credentials; redaction_profile=secret_refs_only
  is an existing EventRecord value and does not grant source access.

  Custody remains with shared model capability resolver refresh completion adapter and Storage''s original seglog/payload
  owners. Store only bounded metadata and opaque authorized source refs; no transcript, diff body, secrets, provider
  response, private absolute path or credential content. Recheck current permission, source deletion/tombstone and
  hold gates before each disclosure; a ref is not permission. Backup captures coherent original events, refs and
  first-receipt custody under BRS-031; derived index is rebuildable, never backup authority. Restore verifies original
  identities and current source availability; missing originals remain unavailable rather than reconstructed from
  an index.

  Historical preparation snapshot (2026-11-19, stale wording in received dfea17a6c4): «Retention policy: PENDING_RETENTION_DECISION.»
  For a PENDING marker no class is selected: candidate RP-RUNTIME-365D (runtime observation), RP-OPERATIONAL-2555D
  (operational diagnostic), or RP-AUTHORITY-INDEFINITE (audit/source lineage) per Case L-3; RT must settle the actual
  role. Existing generic checkpoint/index retain RP-PROJECTION-3GEN and SP-278 source-coupled constraints; no new
  stored derived record is owned here.

  Compatibility: only this exact 1.0.0 schema is a current writer candidate. Historical names/bytes remain unchanged;
  unknown future revisions halt the consumer before advance, never normalize by guessed payload. Withdrawal first
  disables the exact producer''s admission, drains/fences outstanding intents and prohibits append under stale admission.
  Then reader.models.catalog_refresh@1.0.0 refuses disclosure and fences its in-memory token; generic global indexing
  remains available for other families. Re-enable only after governed schema/admission validation and verified SP-278
  rebuild/currentness. No source deletion, history rewrite or zero-cursor substitution is authorized.

  Exact-family oracle matrix for model.catalog_refreshed: Plans/small_owner_event_fixtures.json owns its full EventRecord,
  independent original owner operation/result, original eleven-field receipt and four-field append result, full-value
  commitment, and positive/negative vectors; scripts/pm-small-owner-events.py validates them without registry admission.
  Positive append vectors assume fixture-only resolved membership/retention; actual absent membership and PENDING_RETENTION_DECISION
  refuse activation. Every required envelope field, profile (including redacted_refs_only), actor/correlation/time/payload/subject
  join and same-identity changed semantic value has a refusal vector. The admission matrix cuts missing membership/schema/retention/permission/dedupe/source/original
  intent/original result/current owner acceptance/body commit/current lease/restore controls before append, then
  cuts uncommitted group, unsynced group, receipt exposure and terminal publication. A durable commit with lost
  acknowledgement or lagging custody rows returns the same original result/receipt; no durable commit returns no
  receipt. The original owner acceptance freezes its admission epoch, actual owner session and restore occurrence;
  seal compares all three to current owner/Storage controls. Re-enable never relabels an old intent: fresh acceptance
  uses a different logical operation_id. Recovery never reruns shared model capability resolver refresh completion
  adapter or reconstructs old owner admission. Withdrawal vectors fence pending/prepared and stale-epoch intents,
  preserve previously issued immutable replay without effects, refuse the withdrawn operating reader, keep unrelated
  global indexing, and require governed new admission plus verified SP-278 rebuild/currentness before fresh work.
  Backup/source-deletion/unsupported-version/read-token/CAS negatives refuse disclosure or preserve the old complete
  publication; they cannot fabricate missing originals. Native fsync, concurrent CAS, restore authority and action-spy
  execution of these authored cases remain NOT_RUN.

  Static schema and semantic oracles are Plans/small_owner_event_fixtures.json and scripts/pm-small-owner-events.py.
  Native append durability, crash cuts, backup/restore and live permission/CAS tests are authored obligations, NOT_RUN.
  No writer, handler or native availability follows from this preparation.

  model.catalog_refreshed append and current retry reject replay_policy=projector_replay_only as replay_only_not_appendable
  before semantic receipt resolution. That policy remains compatibility-reader-only; immutable historical semantic/full-value
  reads retain their separate role and unchanged digest. Before terminal publication validate the delivered eleven-field
  first AppendReceipt against protected original committed full-value custody and its exact EventRecord/result;
  a foreign, missing or mutated receipt publishes no success and never undoes or duplicates the already durable
  frame. Each identifier/path regex uses a full-match guard plus CR/LF refusal, with trailing-LF negatives. Its
  exact-family fixture matrix tests replay-only append/retry, every receipt-publication field, encoded project~
  partitions, the inline byte cap and (where reachable) 16383/16384/16385-byte and SP-337 external-body boundaries.

  Checkpoint identity for model.catalog_refreshed: before atomic rebuild publication, validate the nine-field durable
  token against the SP-278 read_token schema with redb_snapshot_id removed and full-match identifier checks. Its
  storage_instance_id, source_selection.storage_instance_id and event_record_index_checkpoint.v1:{storage_instance_id}
  key must identify the Storage instance of this original event; its index_dataset_name must identify its generation_id.
  Match every durable field to the independently captured CURRENT-selected live token after removing only redb_snapshot_id,
  and match the publication frontier_revision to that token. Missing, malformed, foreign, coherently substituted,
  trailing-LF or stale tokens preserve the old rows and checkpoint without effects; never copy an unchecked proposed
  checkpoint. Passive reads validate the same Storage/key/generation joins before comparing the exact selected live
  token. Each exact-family oracle includes these identity failures, persisted-snapshot refusal and immutable-publication
  checks.

  Historical operating reads and rebuild for model.catalog_refreshed authenticate the retained EventRecord against
  Storage''s protected original source and full-value commitment at the selected CURRENT frontier, including Storage-assigned
  sequence_id, observed_at_utc and persisted_at_utc. A retained event valid when written remains readable after
  live owner request/session/admission retirement, including compatibility-reader-only projector_replay_only history;
  never rerun current-writer admission or require a transient old owner request. Current reader withdrawal, permission,
  source presence/deletion/hold and supported-version fences still apply. Forged bytes, foreign family/Storage/source
  selection or missing protected originals refuse disclosure and preserve the old rebuild publication. Caller semantic
  retry continues to exclude Storage-assigned metadata; append/current retry still refuse replay_only_not_appendable.
  Check 11 isolation is exercised by scripts/pm-small-owner-guard-audit.py: each refusal witness starts from a valid
  case, changes one semantic fact and keeps all Storage/source, generation/dataset and selected/durable observation
  copies coherent. Each enforcement rule is removed only in memory; its witnesses must become accepted, unrelated
  witnesses must still reject, and the complete checker must fail. Identifier grammar failures are separate from
  valid-grammar identity mismatches; no production guard is weakened.


  Current selected assignment (2026-11-19): model.catalog_refreshed@1.0.0 is registered for application_or_project
  in Plans/event_family_registry.json, as recorded by Plans/Decision_Log.md#DL-2337. Its event history selects Application
  = RP-MODEL-CATALOG-APPLICATION-90D@1.0.0 (anchor_kind=creation, cardinality_scope=instance), Project = RP-TELEMETRY-90D@1.0.0
  (anchor_kind=creation, cardinality_scope=project); Plans/storage-plan.md#SP-602 owns the event policy''s existing
  anchors, counts, holds and deletion rules. Original sources and coherent backups retain their independent owner
  policies; the event lifetime is not transferred to them. Current append/publication still requires the exact selected
  schema/scope, original custody, current permission, receipt and required producer adoption. Actual missing registration
  or unresolved required custody refuses; native execution remains NOT_RUN. No native adoption, new retention choice
  or governance seal follows.'
gui_related: false
gui_classification_reason: Backend EventRecord contract, not a visual specification.
depends_on:
- CV-622
- SP-602
unblocks: []
acceptance_criteria:
- Exact family semantics, schema, identity, replay and withdrawal checks pass; no admission or native proof follows.
validation_surfaces:
- python3 scripts/pm-small-owner-events.py
risk_class: event_authority_binding_drift
reasoning_tier: high
context_scope: event_authority_DM_20261104
implementation_surfaces:
- Plans/Models_System.md
node_compile_hint:
  mode: contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-045
- reports/event-authority-20261104/DM-search.json
preserved_exact_tokens: []
negative_constraints:
- No Event Authority admission, native readiness, retention choice or new user-visible behavior.
```

## Build practices addendum (DL-2615, 2026-12-02)

DL-2615 makes the build practices Puppet Master's defaults for the software it builds for users. This
addendum defines what evidence the Auditor's blocking findings on a user's build must carry. It creates no
WorkNodes, NodeSeeds or build tasks.

### MS-200 - Auditor blocking findings carry evidence

```yaml
plan_unit_id: MS-200
unit_type: requirement
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Apply PWIZ-126 to the Auditor's findings on a user's build in the Auditor audit-to-repair loop (MS-110,
  MS-112). Every blocking defect finding carries one of three kinds of evidence.

  A run names the steps or command, the input, what came out and what should have come out. A film frame
  names the reviewed commit, frame number and frame sheet. Lines of the change show a silenced or weakened
  check, a broken written rule, or a harm that would be unsafe to cause on purpose.

  PG-062 checks that the evidence is present. After that, the role that accepts findings into the repair loop
  decides whether the evidence shows the stated consequence. Reject a command whose output says nothing about the
  claimed fault as evidence. A blocking claim without evidence cannot start a repair loop.

  List style, naming and structure suggestions and unproven hypotheticals once as non-blocking. A clean
  change has no blocking findings.
gui_related: false
gui_classification_reason: Defines evidence and admission for Auditor findings. It adds no model setting or interface.
depends_on: [MS-110, MS-112, PWIZ-126]
unblocks: []
acceptance_criteria:
  - "Give the Auditor a change with a planted defect. Its blocking finding points to the run, frame at that commit or lines of the broken rule and shows the consequence."
  - "Give the Auditor a clean change. It returns no blocking findings. Any style comment or unproven hypothetical appears at most once and stays non-blocking."
  - "Submit a blocking claim with no evidence and inspect the gate result and repair record. The gate rejects admission and no repair loop starts."
  - "Submit a command whose output says nothing about the fault. The role accepting findings rejects it as evidence even though the tool found an attachment."
validation_surfaces:
  - "python3 scripts/pm-plan-index.py validate"
risk_class: model_role_drift
reasoning_tier: high
context_scope: plans_to_code_model_settings
implementation_surfaces: [Plans/Models_System.md, Plans/Executor_Protocol.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: model_settings_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md#DL-2615"
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A8, earlier edition SHA-256 96261ae74bc0350dd8fe0c9fab1640df34ce9ac0c8139164371597cba8b7f1df, evening edition SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "pm-mail 1202203048 (pm7-build, 2026-12-02): owner split"
preserved_exact_tokens:
  - "Auditor audit-to-repair loop"
  - "blocking defect finding"
  - "frame number"
  - "frame sheet"
  - "the role that accepts findings into the repair loop"
  - "non-blocking"
negative_constraints:
  - "Do not start a repair loop from a blocking claim that lacks evidence."
  - "Do not pass off evidence presence as a judgment that the evidence shows the consequence."
  - "Do not invent a blocking finding on a clean change."
owner_hints: [Plans/Models_System.md, Plans/Executor_Protocol.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-126, ContractName:Plans/Models_System.md#MS-110, ContractName:Plans/Models_System.md#MS-112, ContractName:Plans/Progression_Gates.md#PG-062

## Screen buttons addendum (2026-12-22)

### MS-221 - Add An AI Service Of Your Own

```yaml
plan_unit_id: MS-221
unit_type: integration_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Add a service on Settings, Providers & Accounts adds an AI service that Puppet Master does not list. The
  form asks for a name, for its kind, which is one of the adapter families of this document such as
  OpenAI-compatible, for its address and for its key.
  Continue sends cmd.integration.connection.add with connection_kind provider_service. It saves an inactive
  draft with the name, the kind and the address. The key goes to cmd.credential_source.add and only its
  reference reaches the draft.
  Check service sends cmd.integration.connection.test, which asks the service for its list of models. With a
  good answer cmd.integration.connection.activate turns the service on, and it then stands in the list like
  the others.
  Its models show what the service said about them. An ability it did not state is shown as unknown.
  A draft that is not finished stays in the list as Not set up, with Continue and Remove. It is never offered
  for a chat.
  An address that is not https is refused unless it is on this computer or the local network. An address and
  account that already exist are refused, and the answer names the service.
  Offline, the draft is saved and Check service says that the service was not reached. The key is kept as a
  reference and is not asked for again.
  Without permission to change services the button is greyed out with that reason.
  Local model server is in the list already. It needs an address and no key, so Enter address goes the same way, with
  the kind provider_service, and Save address saves the draft. The form asks which program answers there, Ollama, LM Studio
  or another OpenAI-compatible one, and that choice is the adapter family. It suggests the address the program usually
  has, and Check service says so when another program answers.
  With a key the draft is saved first. Then cmd.credential_source.add takes the key, and
  cmd.integration.connection.update brings its reference and the profile_ref of its account into the draft. Continue on a
  draft opens the form with what is saved and goes on at the first step that is missing. Remove asks once and sends
  cmd.integration.connection.remove. It takes the draft away, and the key when nothing else uses it.
  Edit address on a saved service sends
  cmd.integration.connection.update with expected_connection_generation, the state that the person saw. The rule for
  https and the local network counts for the new address too, before anything is sent to it. The new address is
  tried first and is written only when the chosen program answers there. Until then, and when it does not answer, the
  service goes on with the old one, and the form keeps what was typed. Every other listed service is set up with its key or its
  sign-in and needs no such draft.
  An AI service belongs to the whole app. It is added in the same way when no project is open, with project_id null. A
  service without a key is turned on without a profile_ref.
  Not yet: the draft record does not take the kind provider_service, and neither it nor the request nor the result takes a
  missing project or a missing profile (SIR-077).
  SP-3208 is the step that changes
  it. Until it is done, Add a service and Enter address are greyed out with handler_unavailable and say: Not available yet. No form
  opens, and no draft and no key is saved.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [SIR-035, SIR-077, SSYS-015]
unblocks: []
acceptance_criteria:
  - "Before SP-3208 is done: Add a service, and Enter address at Local model server, are greyed out and say Not available yet, and no draft and no key exist. A listed service with a key or a sign-in is set up as before. Wrong: the form opens and what was typed is lost, or a draft with the kind forge is saved."
  - "After SP-3208 is done: a service with a good address and key goes draft, check, on. Its models are in the picker after the check. Wrong: they are there before it."
  - "The service names a model without a word on pictures: the picker says unknown. Wrong: it says that the model reads pictures."
  - "The key is wrong: the service stays Not set up and says that the key was refused. Wrong: the service was not reached."
  - "http://models.example.test is refused with the reason, and http://localhost:11434 is accepted. Wrong: both are accepted, or both are refused."
  - "Offline: the draft is there after a restart and the key is not asked for again. Wrong: the typed form is gone."
  - "The same address and account again: refused, with the name of the service that has them. Wrong: two services with one key."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: service_used_before_it_is_checked
reasoning_tier: high
context_scope: own_ai_service
implementation_surfaces:
  - Plans/Models_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-22, list of buttons without a command, row 10"
  - "Concepts/PMConcept7.html, pm51-providers-add (concept page)"
preserved_exact_tokens:
  - "MS-221"
  - "cmd.integration.connection.add"
  - "connection_kind"
  - "provider_service"
  - "cmd.credential_source.add"
  - "cmd.integration.connection.test"
  - "cmd.integration.connection.activate"
  - "handler_unavailable"
  - "SP-3208"
negative_constraints:
  - "Do not revive cmd.provider.connection.add."
  - "Do not keep a key in the draft."
owner_hints:
  - Plans/Models_System.md
  - Plans/Shared_Integration_Runtime.md
  - Plans/Multi-Account.md
```

ContractRef: ContractName:Plans/Shared_Integration_Runtime.md#SIR-077, ContractName:Plans/Shared_Integration_Runtime.md#SIR-035, ContractName:Plans/storage-plan.md#SP-3208, ContractName:Plans/UI_Command_Catalog.md#UCC-252

## Screen buttons addendum (2026-12-24)

### MS-222 - Turn A Free Route On

```yaml
plan_unit_id: MS-222
unit_type: command_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  Turn on at a free route sends cmd.free_models.route.enable. It is the other half of cmd.free_models.route.disable
  (MS-121, UCC-213): the same owner, the same route, service and policy scope, the same two generations, and a change for
  future choices only.
  First the owner checks that the route is in the current catalog, that it is still free, and that its service is set
  up. If all three hold, the route is on. Its place in the saved order stays as it was. Whether it is rate limited or
  offline at that moment does not matter: it is on and its row says so.
  When the service is not set up, nothing is turned on. The answer is refused with needs_setup, and the page opens
  the setup of that service that MS-121 names. When the person comes back with it done, the page reads the catalog and the
  policy anew and sends Turn on again as a new request, with a new idempotency_key and the generations of that moment.
  When they come back without it, the route stays off.
  A route that is no longer free is refused with no_longer_free. A route that is on already answers already_enabled and
  changes nothing.
  The shapes are enable_request and enable_result in Plans/free_models_route_contracts.schema.json.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [MS-121, UCC-213]
unblocks: []
acceptance_criteria:
  - "The service of the route is signed in: Turn on makes the route on, and the next choice may use it. Work that already runs keeps its route. Wrong: a running answer changes its route."
  - "The service needs a sign-in: the setup opens, and after it is done the route is on. Wrong: the route is shown as on while nobody is signed in."
  - "The setup is done and the catalog has moved on meanwhile: the second request carries the new generations and the route is on. Wrong: the first request is sent again and answers needs_setup or stale_generation."
  - "The person cancels the setup: the route is off and the order of the list is as before. Wrong: the route goes to the end of the list."
  - "The route costs money since yesterday: no_longer_free and it stays off. Wrong: it is on and costs money."
  - "The list on the page is older than the catalog: stale_generation and nothing changes. Wrong: the wrong route is on."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: free_route_used_before_it_is_ready
reasoning_tier: standard
context_scope: free_route_enable
implementation_surfaces:
  - Plans/Models_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-24, gaps in the plans, group 15"
preserved_exact_tokens:
  - "MS-222"
  - "cmd.free_models.route.enable"
  - "cmd.free_models.route.disable"
  - "enable_request"
  - "enable_result"
  - "needs_setup"
  - "no_longer_free"
  - "already_enabled"
negative_constraints:
  - "Do not turn a whole service on with this button."
  - "Do not create an account or keep a key here."
owner_hints:
  - Plans/Models_System.md
```

ContractRef: ContractName:Plans/Models_System.md#MS-121, ContractName:Plans/UI_Command_Catalog.md#UCC-213, ContractName:Plans/UI_Command_Catalog.md#UCC-253

### MS-223 - Save And Delete A Crew

```yaml
plan_unit_id: MS-223
unit_type: command_contract
status: accepted
owner_doc: Plans/Models_System.md
canonical_text: >-
  New crew, Edit, Add member, Duplicate and Delete on Settings, Personas, Crews send cmd.crew.change with operation save or delete.
  The set-up asks for a name, the members, the lead, what members hand on, how work is shared and how many work at once.
  save writes the whole crew: the name, the members in order with one lead or Nobody (saved_crew_lineup), and these three:
  assignment_strategy, which is manager_directed (Manager directed), member_claim (Members claim work) or same_task (Same task for everyone), the three choices of branching.crew.crew-assignment-strategy; parallelism, 1 to 8, with the meaning of
  branching.crew.crew-parallelism; and member_handoff, which is task_summary (what was asked, done, checked and left),
  test_results, screens_and_findings (screenshots with notes) or full_notes (everything the member wrote down).
  Nobody means that each member works alone and the assistant of the chat collects the results (MS-097).
  A crew has at least two members and no Persona twice. The server may run fewer at once than parallelism says
  (branching.crew.max-agents-per-crew), and the page says so.
  Without a crew_id save makes a crew. With one it changes that crew, and expected_revision must be the revision the
  person saw. The answer names the crew_id and the new revision.
  New crew starts from the group New crews start with: branching.crew.crew-members and the values beside it. The lead, or
  Nobody, is the one of that group. When the group is empty, the person picks the members in the form.
  Who leads (branching.crew.crew-coordinator) says who leads then: with a dedicated coordinator the first one that is picked, and with
  the assistant or nobody it is Nobody. The person can pick another.
  What members hand on has no setting and starts with task_summary. All of this is
  copied. Changing them later changes no crew that exists.
  Add member puts one more Persona into the form. Beside a crew that exists it adds the one that is picked at the end of its
  members and is one save of that crew, with its crew_id, the revision the person saw and everything else as it was. Duplicate opens the form with all of that crew and a free name, and saving it
  is a save without a crew_id, so the first crew stays as it is.
  A crew holds no model and no route (MS-097). It is there in every project and in chats without one.
  delete takes the crew_id and expected_revision, asks once and names the crew. A crew that is at work goes on with what
  it started with, because a start takes its own copy (CWR-037).
  A name that is empty or taken, fewer than two members, the same Persona twice, two leads, and an old revision save
  nothing. The form stays open with what was typed and names the fault. A member whose Persona was deleted since is marked,
  and a save with it is refused.
  When Use crews (branching.crew.crew-enabled) is off, crews can still be made and changed. Starting one stays with the
  Crew sheet.
  The commands for a crew template that an old packet named stay rejected. No button sends them.
  Not yet: no stored record holds a saved crew. branching.crew.crew-members is one lineup for new crews and not a list of
  crews. SP-3208 is the step that brings the record. Until it is done, New crew, Edit, Add member, Duplicate and Delete are greyed
  out with handler_unavailable and save nothing. A run knows manager_directed today and not yet the two others. The same step
  brings member_claim and same_task to it, in a project and in a chat without one, and the run's own explicit_static and adaptive
  stay. It also brings member_handoff to the run. A start copies it from the crew. When a member has done its part, that is what
  it hands to the next member and to whoever leads or collects the results.
gui_related: true
gui_classification_reason: Describes what a person sees and what their press does.
split_recommended: false
depends_on: [MS-097, CWR-037, SP-3208]
unblocks: []
acceptance_criteria:
  - "Before SP-3208 is done: New crew is greyed out and says why, and branching.crew.crew-members is unchanged. Wrong: the form opens and the crew is gone after a restart."
  - "Docs Crew with Planner, Builder and Tester and Tester as lead, handing on test results, 2 at once: after a restart it is in the list with all of that. Wrong: Planner leads because it is first, or what members hand on is lost."
  - "A crew with one member, and one with Planner twice: both are refused and the form names the fault. Wrong: they are saved."
  - "New crews start with has Planner and Tester with Tester as lead, and Who leads says the assistant: New crew opens with Tester as lead. Wrong: the group's lead is overruled."
  - "Members claim work is chosen: the saved crew has member_claim, and after a restart the form shows that choice. Wrong: adaptive, or Manager directed."
  - "Docs Crew is duplicated and the copy gets another lead: Docs Crew has its lead as before. Wrong: both change."
  - "The person changes New crews start with: Docs Crew is as before. Wrong: it has the new members."
  - "Two windows change Docs Crew: the second save is refused and what was typed is still there. Wrong: the last one wins without a word."
  - "Docs Crew is deleted while it works: the work ends as it was started, and the crew is no longer offered. Wrong: the work stops."
  - "A request names a model for a member: invalid_args. Wrong: the crew keeps a model."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: crew_saved_without_a_lead_or_with_models
reasoning_tier: standard
context_scope: saved_crew_change
implementation_surfaces:
  - Plans/Models_System.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Screens lane 2026-12-24, gaps in the plans, group 7"
preserved_exact_tokens:
  - "MS-223"
  - "cmd.crew.change"
  - "saved_crew_lineup"
  - "branching.crew.crew-members"
  - "branching.crew.crew-assignment-strategy"
  - "branching.crew.crew-parallelism"
  - "branching.crew.max-agents-per-crew"
  - "branching.crew.crew-enabled"
  - "member_handoff"
  - "member_claim"
  - "same_task"
  - "expected_revision"
  - "SP-3208"
negative_constraints:
  - "Do not start a crew with this command."
  - "Do not keep a model or a route in a crew."
owner_hints:
  - Plans/Models_System.md
```

ContractRef: ContractName:Plans/Models_System.md#MS-097, ContractName:Plans/Collaborative_Workflows.md#CWR-037, ContractName:Plans/storage-plan.md#SP-3208, ContractName:Plans/UI_Command_Catalog.md#UCC-253
