# Puppet Master — User-Project Project Plan Package Outputs (SSOT)


> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: “Puppet Master” only. No open questions; deterministic defaults per `Plans/Decision_Policy.md`.


This document is the **canonical single source of truth (SSOT)** for the user-project **Project Plan Package** outputs produced by **Puppet Master** and staged under:

`.puppet-master/project/**`

It also defines:
- **seglog canonical persistence** for these artifacts (filesystem is staging/export/cache only)
- **DRY, contract-referenced plan graph** requirements (**sharded-only plan graph**; machine-runnable, headless) with an **optional, non-canonical** derived export for convenience.

> **Do not duplicate:** This file is the SSOT for artifact paths and sharding rules; other docs should link here instead of repeating them.

## 0. Scope (normative)
### Runtime Artifacts (GUI panel) — distinct from this document

This document is the SSOT for **Project Plan Package** artifacts (user-project outputs under `.puppet-master/project/**`). A separate concept is **Runtime Artifacts**: agent-run outputs (diffs, plans, evidence, browser recordings, cost_usage, etc.) displayed in the **Artifacts panel** of the GUI. Those are persisted via seglog `runtime_artifact.*` event types and redb `artifacts_index.v1:{project_id}:{artifact_id}`. The full spec (19 types, JSON schemas, task_id rule, reasoning_tokens, cost_usage, Show in Ledger/Usage, browser recordings) is in **Plans/Runtime_Artifacts_Panel.md**. Do not conflate the two: Project Plan Package = user-project deliverables; Runtime Artifacts = agent-run outputs in the Artifacts panel.

Optional runtime-analysis exports that summarize queue analysis, attempts, safe points, remediation, or blocked outcomes remain projections of canonical runtime data. When materialized, they MUST use canonical runtime identities (`scheduler_pass_id`, `attempt_id`, `safe_point_id`, `remediation_root_id`) and faithfully reflect blocked/local-work-preserved state rather than inventing separate artifact-local identity.

Debug/runtime targets are workspace-bound for Project Plan Package linkage only when PM can map them to the current project through `project_id`, `dev_session_id`, workspace preview `/browser` identity, DAP session identity, or explicit user-confirmed project binding.

### P5 project-output artifact recovery requirements

- Historical P5 recovery note, superseded for validation-report naming: `Project_Output_Artifacts.md`, `FileManager.md`, `newtools.md`, and `assistant-memory-subsystem.md` formed a stronger artifact/event/runtime-observability gap cluster. The current validation-report family is `auditor_cycle_report`; legacy `validation_pass_report.pass_verdict` survives only in compatibility mirrors with `compatibility_only: true` and `cycle_report_ref`. The remaining identity/open-by-identity observations are lineage inputs and do not override implementation-facing PlanUnits.
- Historical P5 recovery note, superseded for validation-report naming: artifact / persistence / lineage owner docs exposed field-family holes that downstream sweeps surfaced. Active canon resolves Auditor cycle identity through `auditor_cycle_report`; legacy `validation_pass_report` mirrors may carry pass-shaped fields only with `compatibility_only: true` and `cycle_report_ref`. The remaining project/thread/run/attempt/account identity, artifact registration, open-by-runtime-identity, and storage-owner observations remain lineage inputs for their owner docs.
- **`Plans/plan_graph.schema.json` + `Plans/project_plan_node.schema.json` + `Plans/project_plan_graph_index.schema.json`** - **Why impacted:** These are the executable graph contracts. - **Old assumption:** Lexicographic node selection, weak dependency duality (`depends_on` vs `blockers/unblocks`), no package/seam/worktree/account identity. - **New model pressure:** Need node/package/seam/lane/promotion/safe-point fields, multi-project scoping, and alignment with scored ready-set scheduling.
- Historical P5 recovery note, superseded for validation-report naming: earlier project artifact / file-management gaps cited `validation_pass_report`, `skipped`, and Pass-1 lineage contradictions. Active canon resolves the report family through `auditor_cycle_report`; compatibility exports may mirror legacy pass fields only with `compatibility_only: true` and `cycle_report_ref`. The `project_id`, open-by-identity, and attempt-scoped evidence concerns remain lineage inputs for their owner docs.
- `Ledger` - must be exact, but exact does not mean fully materialized at once - filtered query + paging + stable sort are required - export can retrieve more than the viewport, but normal browsing should stay slice-based
- Auditor cycle reports require `provider` and `model` values matching the resolved Auditor loop provider/model and may mirror those values into legacy `validation_pass_report` compatibility exports.
- Historical lineage fragmentation around a three-pass sweep is superseded: `auditor_cycle_report` is the canonical report family, while `validation_pass_report` is a compatibility mirror that carries `compatibility_only: true`, `cycle_report_ref`, lineage fields, and no independent scheduling or model settings.
- State the precedence rule directly in `Contracts_V0.md`. - Reject multi-selector route payloads as non-canonical.
- Promote artifact/memory/live/runtime-observability records to full owner status: - align project-artifact events to EventRecord-level identity, - add missing artifact types, - define an `OpenArtifact`-style FileManager contract plus required supporting projections, - register `memory.*`, `live.*`, doctor/custom-headless, and handoff lifecycle events where they truly belong.
- The canonical-storage side is already disciplined: - `seglog` is canonical - JSONL mirror is derived (Amended 2026-10-31 (DL-270): the always-on JSONL mirror is retired, SP-339; `seglog` stays canonical, and people read stored state through pm db dump, pm inspect, pm tail and pm export, which gives JSONL or JSON on request) - Project Plan Package artifacts are canonically persisted and filesystem materializations are staging/export/cache - packaged document sets already have explicit `manifest.json` ownership
- `Plans/FileSafe.md` - **Why impacted:** Defines the structure of the active plan and write scopes. - **Old assumption:** `Phase/Task/Subtask/Iteration` hierarchy is the only way to organize work; single active plan. - **New model pressure:** Needs to support "Pack" or "Seam" based scopes and potentially concurrent active contexts.
- `acknowledged` concerns should reduce repeat in-app surfacing, but they must not mask an active blocked state if the underlying condition still blocks progress.
- Source Control and artifact navigation surfaces are showing a broader object-identity problem: - `GitHub_Integration.md` still frames worktree ownership around `run/tier` - `FileManager.md` already wants identity-based artifact opening, but its open contract is still too path-first - `Runtime_Artifacts_Panel.md` is missing `attempt_id` in its canonical id set and does not yet absorb trust-tier / degraded-artifact semantics cleanly
- `workflow_run_id` links Auditor cycles in a sweep, but it is not enough by itself to relate the sweep to `wizard_id`, staged requirements state, or the later launched run; compatibility pass mirrors must point back to the canonical `auditor_cycle_report` through `cycle_report_ref`.
- Export correctness now depends on the earlier projection-trust work. - Recommended rule: - exports derived from stale/degraded projections must either: - disclose trust state in the export/manifest - or re-query from canonical/current backing data before export
- `Project_Output_Artifacts.md` is clear that canonical persistence is seglog-first and filesystem materialization under `.puppet-master/project/**` is staging/export/cache only.
- Adjacent owner reference remains `Plans/Runtime_Artifacts_Panel.md` for this recovery seam.
- Adjacent owner reference remains `Plans/Runtime_Artifacts_Panel.md` for this recovery seam.
- Reserve system notifications for sparse, high-value events. - Keep blocked-state persistence semantically stronger than dismissible warning surfaces.
- Artifact and file-opening semantics are not yet fully aligned with recovery/run-aware identity: - `FileManager.md` is moving toward identity-based opens - `Runtime_Artifacts_Panel.md` and related surfaces still need a tighter canonical id/trust/freshness contract
- acknowledged concerns must reduce noise without suppressing true blockers - recovery snapshots in wizard-driven flows need enough intent/wizard-step state to avoid restoring into the wrong execution mode
- The evidence schema cannot cleanly encode route-payload mismatch reports, alias/deprecation findings, or passthrough/correlation failures in a stable machine-readable form.
- `Runtime_Artifacts_Panel.md` also confirms that artifact surfaces are identity-native and project-scoped, but it still does not fully own the open-resolution path. It references File Manager for open-by-artifact identity, which means the open contract boundary is still under-specified.
- The current docs already contain several different export families: - config sync/export bundles (`.pm-bundle`) - render/preview exports (for example Mermaid `SVG` / `PNG`) - runtime artifact export from the Artifacts panel - Usage/Ledger CSV/JSON exports - project-output materialization and optional derived exports under `.puppet-master/project/**` - generic thread/run history export from seglog / JSONL mirror (Amended 2026-10-31 (DL-270): the export reads seglog through pm export, JSONL or JSON on request, SP-339; there is no JSONL mirror source)
- Auditor cycle reports and legacy pass-report compatibility mirrors are upstream artifacts, not execution attempts, but they must bridge `/session`, `/node/attempt`, and `/history/ledger/search` views through wizard/session lineage, staged artifact bundle refs, promoted artifact tree refs, and launched `run_id?` when execution later starts from the validated output.
- Auditor validation reports are hard-gating canon for promotion and launch decisions, so weak identity in those upstream artifacts must block downstream export, History/Ledger, or run-handoff claims until the lineage bridge is explicit.
- Artifact lineage fields include `linked_artifact_id?` and `logical_artifact_id?` when a renderable output points at another durable artifact or a stable logical artifact identity across materializations.
- Generated and staged artifacts may enter the UI as `generated://<artifact_id>` or `artifact:<artifact_id>` non-path subjects before any backing file path exists; `artifact_id` remains the identity that open routes, previews, and manifests preserve.
- `Runtime_Artifacts_Panel.md` depends on open-by-identity behavior, so Project Output artifact records must expose enough identity and resolver metadata that surfaces do not get re-invented as per-surface open contracts.
- Project summary exports must keep `project health`, `project activity`, and `project attention` separate: health covers setup `/integrity/config`, activity covers active `/paused/queued/background` execution, and attention covers user/operator action needs.
- event aliasing discipline applies to artifact event families: compatibility aliases may exist only as declared aliases to canonical event/artifact types, never as independent persistence identities.
- Project identity must remain stable across path moves, `/rebinds`, and worktree-aware flows; exported records carry the project identity instead of deriving it from the current filesystem path.
- CSV `/table` exports are convenience view exports, not canonical archival exports; when built from stale or `/degraded` projections they must disclose trust state or re-query canonical backing data before export.
- Artifact and record exports preserve canonical IDs and `/refs`; they must not invent export-local shadow identity for artifacts, receipts, records, or related runtime refs.
- Project display settings follow the already-emerging `app-default` plus project-specific `/override/effective` grammar so inherited defaults and effective overrides remain visible in exported state.
- Negative ID rules are part of artifact lineage: do not invent feature-local receipt IDs, do not create artifact-local cost models, and do not conflate runtime artifacts with Project Plan Package artifacts.


ContractRef: ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/storage-plan.md

- This spec applies **ONLY** to **user projects generated by Puppet Master**.
- User projects **DO NOT** contain a `Plans/` folder.
  - Any `Plans/*.schema.json` and `Plans/*.md` references in this document refer to **Puppet Master internal** schemas/contracts and are **not copied into user projects**.
## 1. Canonical persistence vs filesystem staging

- **Canonical persistence:** seglog is the canonical store for Project Plan Package artifacts (see §8).
- `seglog` is the storage-layer append-only event log for artifact persistence; `usage_event` remains a usage-domain object identity and is not a rename target for seglog references. When an artifact also has cost/accounting lineage, the bridge is `usage_event_ref`; that bridge never replaces `artifact_id`, `logical_path`, or the seglog event identity.
- **Filesystem under `.puppet-master/project/**`:** staging/export/cache only.
  - It MUST be **regenerable** by replaying seglog artifact events.
  - A validator MUST be able to verify byte-identical reconstruction via hashes (see §9).

ContractRef: SchemaID:pm.project-plan-graph-index.v1, Gate:GATE-001, ContractName:Plans/Project_Output_Artifacts.md

## 2. Required artifact set (SSOT) — Project Plan Package


These are the **required artifacts** (staging paths in the user workspace) and **must be persisted canonically in seglog**:

1) `.puppet-master/project/requirements.md`  
2) `.puppet-master/project/contracts/` (Project Contract Pack)  
3) `.puppet-master/project/plan.md`  
4) `.puppet-master/project/plan_graph/` (**canonical; sharded plan graph**) containing:
   - `index.json` (entrypoints, subgraph listing, schema version, validation pointers)
   - `nodes/<node_id>.json` (one node per file)
   - optional `edges.json`
5) `.puppet-master/project/acceptance_manifest.json`  
6) `.puppet-master/project/auto_decisions.jsonl`  
7) Optional (non-canonical derived export):
   - `.puppet-master/project/plan_graph/exports/plan_graph.monolithic.json` (monolithic export; NOT required; NOT canonical)
8) Optional (GUI):
    - `.puppet-master/project/ui/wiring_matrix.json`
    - `.puppet-master/project/ui/ui_command_catalog.json`
9) Required (derived verification outputs — non-canonical with respect to planning decisions; canonical with respect to verification outputs):
    - `.puppet-master/project/traceability/requirements_quality_report.json` (machine-readable; schema: `pm.requirements_quality_report.schema.v1`)
    - `.puppet-master/project/traceability/requirements_coverage.json` (machine-readable; schema: `pm.requirements_coverage.schema.v1`)
    - `.puppet-master/project/traceability/requirements_coverage.md` (human-readable projection; MUST match JSON counts/IDs exactly)
10) Optional (human convenience derived output; non-canonical):
    - `.puppet-master/project/quickstart.md` (deterministic command quickstart; AI correctness and validator correctness MUST NOT depend on this file)

**GUI artifact trigger rule (normative):**
- If the generated project includes interactive GUI surfaces that dispatch `UICommand` IDs, Puppet Master MUST emit both `.puppet-master/project/ui/wiring_matrix.json` and `.puppet-master/project/ui/ui_command_catalog.json`.
- If no interactive GUI surface is in scope, both files MAY be absent.
- A project MUST NOT emit only one of the two GUI artifacts.

ContractRef: SchemaID:pm.requirements_quality_report.schema.v1, SchemaID:pm.requirements_coverage.schema.v1, Gate:GATE-011, ContractName:Plans/Project_Output_Artifacts.md

### 2.1 Canonical staging tree

```text
.puppet-master/project/
  requirements.md
  contracts/
    index.json
    ... contract files (pack members) ...
  plan.md
  plan_graph/                # canonical sharded plan graph
    index.json
    nodes/
      <node_id>.json
    edges.json               # optional
    exports/
      plan_graph.monolithic.json  # optional derived export (non-canonical)
  acceptance_manifest.json
  auto_decisions.jsonl
  ui/                        # optional (GUI)
    wiring_matrix.json       # optional (GUI)
    ui_command_catalog.json  # optional (GUI)
  traceability/                          # required derived verification outputs (see §11)
    requirements_quality_report.json     # machine-readable (pm.requirements_quality_report.schema.v1)
    requirements_coverage.json           # machine-readable (pm.requirements_coverage.schema.v1)
    requirements_coverage.md             # human-readable projection (matches JSON counts/IDs)
  quickstart.md                          # optional derived human convenience file (see §12; non-canonical)
```

## Ledger Compile Addendum - pldg-20260624-001-provider-updates

This addendum compiles accepted provider-update ledger atoms into project output packaging requirements. It does not create WorkNodes, NodeSeeds, executable queues, implementation files, generated governance artifacts, or production build tasks.

### POA-050 - Generated Media Output Packaging And Provenance

```yaml
plan_unit_id: POA-050
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Generated media outputs become project artifacts by durable local artifact reference, content hash, provider route/account/model metadata, generation parameter summary, provider receipt refs, provenance caveats, expiry warnings, and source lineage. Project Output Artifacts consumes Runtime Artifacts and Media route truth; it owns packaging/export identity, not provider execution behavior. Expiring provider URLs such as MiniMax Image-01 URL outputs require explicit capture status and 24-hour expiry warning before being treated as durable project outputs. Antigravity OAuth/internal `gemini-3.1-flash-image` outputs may package generated-image artifacts only through durable local refs, content hash, non-secret route/proof refs, and private/unofficial endpoint caveats.
gui_related: true
gui_classification_reason: Generated media artifact packaging, export identity, and expiry/provenance presentation are user-visible output behavior.
depends_on: [RAP-032, RAP-033, MGAC-095, MGAC-096]
unblocks: []
acceptance_criteria:
  - Generated media project outputs reference durable local artifacts and hashes.
  - Provider receipt refs and route/account/model metadata are preserved without secrets.
  - Expiring provider URLs are disclosed and not treated as durable storage.
  - Output packaging consumes, rather than redefines, Media and Runtime Artifact route truth.
  - Antigravity internal generated-image outputs preserve support-state/provenance caveats and exclude OAuth/session material.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260624-001-provider-updates
risk_class: generated_media_output_packaging_drift
reasoning_tier: high
context_scope: generated_media_output_artifacts
implementation_surfaces: [Plans/Project_Output_Artifacts.md, future artifact export/package system]
node_compile_hint: {mode: generated_media_output_packaging, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - pldg-20260624-001-provider-updates:atom-0121
  - pldg-20260624-001-provider-updates:atom-0133
  - pldg-20260624-001-provider-updates:atom-0137
  - pldg-20260624-001-provider-updates:atom-0142
source_atom_ids: [atom-0031, atom-0033, atom-0034, atom-0121, atom-0130, atom-0133, atom-0134, atom-0136, atom-0137, atom-0142]
preserved_exact_tokens: ["generated media", "project outputs", "provider receipt", "content hash", "24-hour expiry", "MiniMax Image-01", "OpenAI/Codex subscription", "C2PA", "SynthID", "gemini-3.1-flash-image", "image/jpeg", "a60c8987f42ebb678426affb79d55f49f3efe8feebc8c09ba86772bfa91d9f5d"]
negative_constraints:
  - Do not treat provider URL outputs as durable project artifacts without capture status and expiry disclosure.
  - Do not store provider secrets in project output artifacts.
  - Do not make Project Output Artifacts the owner of provider execution behavior.
  - Do not store OAuth tokens, refresh tokens, account identifiers, local credential paths, full HTTP payload logs, or secrets in project output artifacts.
owner_hints: [Plans/Project_Output_Artifacts.md, Plans/Runtime_Artifacts_Panel.md, Plans/Media_Generation_and_Capabilities.md]
```

### 2.2 Non-canonical execution workspace (sidecar) — `.puppet-master/workspace/**`

The **Project Plan Package** (this document) is staged under `.puppet-master/project/**`.

Separately, Puppet Master maintains an execution **workspace sidecar** (ephemeral, non-canonical) under:

`.puppet-master/workspace/<project>/<phase>/<task>/<subtask>/`

This sidecar exists to support deterministic, low-bloat context management without polluting user repos.

Rule: Puppet Master MUST store Attempt Journal and Parent Summary artifacts in the workspace sidecar by default, and MUST treat them as execution-time artifacts (not part of the canonical Project Plan Package).

ContractRef: ContractName:Plans/Contracts_V0.md#AttemptJournal, ContractName:Plans/Contracts_V0.md#ParentSummary, ContractName:Plans/agent-rules-context.md#FeatureSpecVerbatim

Reserved runtime subtree note:
- `.puppet-master/state/**` is reserved for project-local runtime state such as optional local seglog, redb files and recovery manifests (index_meta.json, seglog CURRENT and manifest), and backups, when enabled by `Plans/storage-plan.md`. Amended 2026-10-31 (DL-270): no JSON or JSONL mirror files of state live there (SP-339). Amended 2026-11-01 (DL-270, SP-015, SP-345): PM keeps no store in the project folder, so nothing is written under `.puppet-master/state/`; project-scoped runtime state lives under `<data root>/projects/<project_id>/state/`, and the subtree stays reserved so nothing else claims it.
- `.puppet-master/project/**` remains the canonical staged Project Plan Package tree.
- `.puppet-master/workspace/**` remains the non-canonical execution sidecar and MUST NOT be repurposed as canonical storage.

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Project_Output_Artifacts.md

Recommended contents (non-exhaustive):
- `AGENTS.md` (scoped instruction file for this subtree; managed or user-owned depending on mode)
- `parent_summary.md`
- `attempt_journal.md`
- Iteration run artifacts (logs, snapshots, per-iteration output)

Rule: Promotion of stable learnings into scoped `AGENTS.md` MUST follow Promotion rules and MUST preserve `AGENTS.md` lightness budgets.

ContractRef: ContractName:Plans/Contracts_V0.md#PromotionRules, ContractName:Plans/Contracts_V0.md#AgentsMdLightEnforcement

### 2.3 Document Set packaging for large Markdown/text artifacts

When Markdown/text artifacts under `.puppet-master/**` reach configured size triggers, Puppet Master MUST package them as Document Sets per `Plans/Document_Packaging_Policy.md` and MUST run the required packaging audits before run completion.

ContractRef: ContractName:Plans/Document_Packaging_Policy.md, Gate:GATE-014, SchemaID:pm.project-plan-graph-index.v1

**On-disk path convention:** When packaging triggers are reached for a Markdown/text artifact, the canonical packaged form is a `.docset/` directory adjacent to the original file path (e.g. `.puppet-master/project/requirements.md.docset/`). The original file path MUST remain present as a deterministic pointer stub (derived artifact) pointing to the Document Set entrypoint. Full convention defined in `Plans/Document_Packaging_Policy.md §7`.

ContractRef: ContractName:Plans/Document_Packaging_Policy.md#7, Gate:GATE-014

**Canonical truth:** For any large Markdown/text artifact, the artifact inventory recognizes either:
- the file path as canonical (when no `.docset/` exists), or
- the `.docset/` directory as canonical with the file path as a derived pointer stub (when packaging has occurred).

ContractRef: ContractName:Plans/Document_Packaging_Policy.md#7, Gate:GATE-014

### Canonical persistence for packaged Document Sets

When packaging occurs for a logical Markdown/text artifact:
- `<logical_artifact_path>.docset/00-index.md` is canonical.
- `<logical_artifact_path>.docset/manifest.json` is canonical.
- shard files under `<logical_artifact_path>.docset/` are canonical.
- audit outputs under `<logical_artifact_path>.docset/evidence/` are canonical verification artifacts.
- `<logical_artifact_path>` remains present only as a derived pointer stub.

Generated `.docset/**` contents are packaging outputs, not new packaging inputs; verifiers and generators MUST NOT recurse and package Document Set members again.

ContractRef: ContractName:Plans/Document_Packaging_Policy.md#7, Gate:GATE-014

The plan graph contract remains unchanged: canonical user-project plan graph is still sharded JSON at `.puppet-master/project/plan_graph/index.json` with node shards under `nodes/<node_id>.json`.

ContractRef: SchemaID:pm.project-plan-graph-index.v1

## 3. Schema alignment (critical; do not rename fields)

This document uses the exact terminology/field names of the canonical schemas under `Plans/`:

- `Plans/project_plan_graph_index.schema.json` (`pm.project-plan-graph-index.v1`)
  - index `nodes[].path`, `nodes[].sha256`
  - index `schema_version`, `entrypoints`, `execution_ordering`, `validation.targets`
- `Plans/project_plan_node.schema.json` (`pm.project-plan-node.v1`)
  - node `contract_refs`, `evidence_required`, `allowed_tools`, `tool_policy_mode`, `policy_mode`, `change_budget`,
    `blockers`, `unblocks`, `status`, `evidence_pointer`, `verifier_result`, `decision_refs`, `spec_lock_requirements`
    (and optional `depends_on`)
- `pm.project-plan-graph.v1` (optional derived monolithic export)
  - `plan_graph/exports/plan_graph.monolithic.json` is a monolithic wrapper over the same node object fields as `pm.project-plan-node.v1` (inlined nodes), plus graph-level `graph_id`, `entrypoints`, and `validation.targets`.
- `Plans/contracts_index.schema.json` (`pm.project_contracts_index.schema.v1`)
- `Plans/acceptance_manifest.schema.json` (`pm.acceptance_manifest.schema.v1`)
- `Plans/auto_decisions.schema.json` (`pm.auto_decisions.schema.v1`)
- `Plans/requirements_quality_report.schema.json` (`pm.requirements_quality_report.schema.v1`)

The schemas are authoritative; this doc defines **paths, sharding, DRY requirements, and cross-file integrity rules**.

## 4. Contract layers (two-layer model)

### A) Platform Contracts (internal SSOT; not copied into user projects)


Platform Contracts define Puppet Master-internal invariants (event model, tool IDs, policy semantics, decision policy, etc.).  
They may be **referenced** from project artifacts by stable IDs (for example `PolicyRule:*`, `SchemaID:*`) but are **not embedded verbatim** in user projects.

### B) Project Contracts (generated per user project)


Project Contracts are generated per user project and stored under:

`.puppet-master/project/contracts/` (Project Contract Pack)

They are the **canonical** source for project-specific specs/boundaries, and they are referenced by stable `ProjectContract:*` IDs.

#### Required: `contracts/index.json` (Project Contract Pack index)


- Path: `.puppet-master/project/contracts/index.json`
- Schema: `Plans/contracts_index.schema.json` (`pm.project_contracts_index.schema.v1`)
- Purpose: canonical mapping from `ProjectContract:*` → `{ kind, path, sha256, ... }`
  - `contracts[].contract_id` is the canonical ID (must match `^ProjectContract:` per schema)
  - `contracts[].path` MUST be contract-pack relative (relative to `.puppet-master/project/contracts/`)

ContractRef: SchemaID:pm.project_contracts_index.schema.v1

DRY rule (normative): node shard `contract_refs` and acceptance check `contract_refs` MUST reference `contracts[].contract_id` values from this index. In a project with interactive GUI surfaces that dispatch `UICommand` IDs, a node shard whose scope creates or changes such elements or wires their handlers also carries `UICommand:<UICommandID>` wiring references that resolve in `ui/ui_command_catalog.json` (`Plans/interview-subagent-integration.md` ISI-003); they reference, and never inline, the wiring artifacts and add to its `ProjectContract:*` entries rather than replacing them.

ContractRef: SchemaID:pm.project_contracts_index.schema.v1, ContractName:Plans/DRY_Rules.md#7

## 5. DRY enforcement (contract-referenced graph)

### 5.1 Node shards MUST reference Project Contract IDs

- Every plan node shard (`plan_graph/nodes/<node_id>.json`) MUST include `contract_refs` with **at least one**
  `ProjectContract:*` entry (required by schema).
- Node shards MUST NOT repeat or inline the contract pack’s canonical specifications; use `contract_refs` instead.

ContractRef: SchemaID:pm.project-plan-node.v1, ContractName:Plans/DRY_Rules.md#7

### 5.2 Acceptance is cross-referenced, not duplicated

- `acceptance_manifest.json` MUST reference:
  - node IDs via `nodes[].node_id`
  - project contract IDs via `nodes[].checks[].contract_refs` (include relevant `ProjectContract:*` entries)
- Acceptance manifest checks MUST cover node checks:
  - Every node shard `acceptance[].check_id` MUST appear under that same `node_id` in `acceptance_manifest.json`.

ContractRef: SchemaID:pm.acceptance_manifest.schema.v1, Gate:GATE-001, ContractName:Plans/Project_Output_Artifacts.md

### 5.3 Human plan may repeat summary, but must point to canonical contracts


`plan.md` is for humans; it may summarize for readability, but any repeated spec text MUST include a canonical pointer:

ContractRef: ContractName:Plans/DRY_Rules.md#7

`Canonical source: ProjectContract:<...>`

ContractRef: ContractName:Plans/DRY_Rules.md#7

## 6. Autonomy + decision logging (no human-required decisions)

- Deterministic defaults are defined in `Plans/Decision_Policy.md` and MUST be applied autonomously.
  - ContractRef: `PolicyRule:Decision_Policy.md`
- All ambiguities (where multiple valid options exist) MUST be recorded to `.puppet-master/project/auto_decisions.jsonl`
  (newline-delimited JSON; each row conforms to `Plans/auto_decisions.schema.json`).
- `.puppet-master/project/auto_decisions.jsonl` is the canonical user-project decision log only; Puppet Master internal SSOT maintenance decisions continue to use `Plans/auto_decisions.jsonl`.
- User-project auto-decision rows MUST conform to `pm.auto_decisions.schema.v1` exactly.
- For user-project outputs, canonical persistence remains seglog first; decision rows are projected to `.puppet-master/project/auto_decisions.jsonl` as a regenerable filesystem artifact.
- Puppet Master MUST continue execution without requiring humans to resolve ambiguities (the log is for traceability, not gating).

ContractRef: SchemaID:pm.auto_decisions.schema.v1, PolicyRule:Decision_Policy.md§4

- Optional HITL approvals are supported at approval-boundary nodes but are not required:
  - use node `tool_policy_mode: "ask"` (schema: `pm.project-plan-node.v1`) to mark approval boundaries.

## 7. Plan graph requirements (**sharded-only canonical** + optional derived export)


Puppet Master MUST produce user-project plans as a **sharded-only plan graph** under:

ContractRef: SchemaID:pm.project-plan-graph-index.v1, ContractName:Plans/Project_Output_Artifacts.md

`.puppet-master/project/plan_graph/`

ContractRef: SchemaID:pm.project-plan-graph-index.v1

The sharded graph is the **canonical** headless execution input. `plan.md` remains the required human-readable view.

### Policy: Sharded-only plan graph entrypoint (locked decision)

- The canonical user-project plan graph entrypoint is **always** `.puppet-master/project/plan_graph/index.json`.
- Node files live at `.puppet-master/project/plan_graph/nodes/<node_id>.json`.
- An optional edges file may live at `.puppet-master/project/plan_graph/edges.json`.
- **There is NO canonical `.puppet-master/project/plan_graph.json`.**
- If a monolithic export is materialized, it MUST be:
  - labeled as a derived/export artifact (not canonical),
  - placed at `.puppet-master/project/plan_graph/exports/plan_graph.monolithic.json`,
  - validated only as a consistency check against the sharded graph (never as the canonical input for orchestration or validation).
- This is a **locked decision**; no open questions remain.

ContractRef: SchemaID:pm.project-plan-graph-index.v1, ContractName:Plans/Project_Output_Artifacts.md

### 7.0 Node ID determinism (normative; applies to all sharded graphs)

- Node IDs MUST be **stable and deterministic** across runs given the same inputs.
  - MUST NOT depend on timestamps, randomness, session IDs, or nondeterministic ordering.
  - MUST be reproducible from a canonical representation of the node intent (so shard filenames are stable).

ContractRef: Invariant:INV-005, PolicyRule:Decision_Policy.md§2

### 7.1 `plan_graph/index.json` (required; canonical entrypoint)

- Path: `.puppet-master/project/plan_graph/index.json`
- Schema: `Plans/project_plan_graph_index.schema.json` (`pm.project-plan-graph-index.v1`)

Normative requirements:

- The graph MUST be executable headless (no reliance on GUI-only artifacts).
- `schema_version` MUST be present and MUST match the schema’s expected version for `pm.project-plan-graph-index.v1`.
- `nodes[]` MUST list every node shard and MUST include at minimum:
  - `path` as the shard-relative path: `nodes/<node_id>.json`
  - `sha256` as the SHA-256 of the referenced shard file bytes (hex)
ContractRef: SchemaID:pm.project-plan-graph-index.v1, ContractName:Plans/Project_Output_Artifacts.md
- `entrypoints` MUST be present and MUST reference existing node IDs.
- `execution_ordering` MUST be present and MUST define deterministic readiness/selection/completion behavior.
  - `execution_ordering.node_state_source` MUST be `plan_graph/nodes/<node_id>.json`.
- `validation.targets` MUST include validation pointers sufficient to validate the graph in isolation, including at minimum:
  - `acceptance_manifest` (recommended relative path: `../acceptance_manifest.json`)
  - `contracts_index` (recommended relative path: `../contracts/index.json`)
- Overseer semantics for status transitions and auto-marking MUST follow `Plans/Executor_Protocol.md`.
- Dependency semantics are canonicalized as follows: `blockers[]` is the readiness-driving dependency list, `unblocks[]` is the forward adjacency projection, `depends_on[]` is optional compatibility metadata only, and `edges.json` (if materialized) is a derived consistency artifact rather than an authority.

ContractRef: SchemaID:pm.project-plan-graph-index.v1, ContractName:Plans/Executor_Protocol.md

### 7.2 `plan_graph/nodes/<node_id>.json` (required; one node per file)


- Path: `.puppet-master/project/plan_graph/nodes/<node_id>.json`
- Schema: `Plans/project_plan_node.schema.json` (`pm.project-plan-node.v1`)

Required fields include (see schema for full detail):  
`node_id`, `objective`, `contract_refs`, `acceptance`, `evidence_required`, `allowed_tools`, `tool_policy_mode`,
`policy_mode`, `change_budget`, `blockers`, `unblocks`, `status`, `evidence_pointer`, `verifier_result`,
`decision_refs`, `spec_lock_requirements`.

Node completeness rules (normative; sharding requirement):

- Each node file MUST contain, at minimum:
  - `objective`
  - `contract_refs`
  - `acceptance`
  - `evidence_required`
- `allowed_tools` and policy declaration (`policy_mode` and/or `tool_policy_mode` per schema)
- `change_budget`
- `blockers` and `unblocks`
- execution lifecycle fields: `status`, `evidence_pointer`, `verifier_result`
- deterministic decision and readiness fields: `decision_refs`, `spec_lock_requirements`
ContractRef: SchemaID:pm.project-plan-node.v1, ContractName:Plans/Project_Output_Artifacts.md

ContractRef: SchemaID:pm.project-plan-node.v1, Gate:GATE-001

Integrity rules:

- In-file `node_id` MUST exactly match `<node_id>` in the filename.
- Every node MUST include `contract_refs` with at least one resolvable `ProjectContract:*` (DRY; see §5.1).
- Every node MUST include automatable `acceptance[]` criteria (no manual-only checks).
- Every node MUST declare `allowed_tools`, `tool_policy_mode`, `policy_mode`, and `change_budget` to bound autonomy and blast radius.
- Every node MUST declare `evidence_required` (reserved output path) so evidence production is enforceable.
- `evidence_required.path` is a **reserved logical output path** for execution evidence (not part of the Project Plan Package’s initial output);
  it MUST be consistent between the node shard and the acceptance manifest for that node.

ContractRef: SchemaID:pm.project-plan-node.v1, Gate:GATE-001, ContractName:Plans/Project_Output_Artifacts.md

### 7.3 `plan_graph/edges.json` (optional)

If present, `.puppet-master/project/plan_graph/edges.json` MUST be consistent with dependency semantics expressed in node shards
(`blockers`, `unblocks`, and optional `depends_on`).

`edges.json` MUST NOT be required for headless execution and MUST NOT override shard-local `blockers[]` readiness semantics.

ContractRef: Gate:GATE-001, ContractName:Plans/Project_Output_Artifacts.md

### 7.4 Optional derived export: `plan_graph/exports/plan_graph.monolithic.json` (non-canonical)


Puppet Master MAY export a monolithic graph for convenience:

- Path: `.puppet-master/project/plan_graph/exports/plan_graph.monolithic.json`
- Schema: `pm.project-plan-graph.v1` (portable monolithic graph)

If present:

- It MUST be a faithful, lossless projection of the canonical shard set (same node IDs, same node fields, same `entrypoints`).
- It is **NOT** the canonical plan representation and MUST NOT be required for validation or orchestration.

ContractRef: SchemaID:pm.project-plan-graph.v1, ContractName:Plans/Project_Output_Artifacts.md

| Schema-id gap | Status |
|---|---|
| `SCHEMAID-GAP-PROJECT-PLAN-GRAPH-V1`: no schema file defines `pm.project-plan-graph.v1`, the optional monolithic export above (inlined `pm.project-plan-node.v1` node objects plus graph-level `graph_id`, `entrypoints` and `validation.targets`). It is not a stale spelling of a defined id: `pm.project-plan-graph-index.v1` (`Plans/project_plan_graph_index.schema.json`) is the sharded index with `nodes[].path` and `nodes[].sha256`, and `pm.plan_graph.schema.v1` (`Plans/plan_graph.schema.json`) is the Puppet Master self-build graph with `graph_scope` fixed to `puppet-master-repo-build`. | Open. **Owner:** POA-023 (this section 7.4, `Plans/Project_Output_Artifacts.md`) owns the export schema for `pm.project-plan-graph.v1`; the reference keeps its id, and neither the monolithic export nor any existing schema id changes. **Closure condition:** a schema companion for `pm.project-plan-graph.v1` is registered that validates the export as a lossless projection of the canonical shard set, with every node inlined as a full `pm.project-plan-node.v1` object (same node IDs, same node fields) and the same `entrypoints`; refuses an index-only payload whose nodes carry only `path` and `sha256` references; and keeps the export optional for orchestration, so no validator or headless scheduler requires it. Content check under decisions lead ruling 788a; gap row with owner and closure condition approved 2026-12-12 (ruling bc0e). |

## 8. Seglog canonical persistence contract (artifact events)


All Project Plan Package artifacts are **canonical in seglog**. The filesystem tree is a regenerable export/cache only.

### 8.1 Required seglog fields (per artifact event)

Each persisted artifact event is one `Plans/Contracts_V0.md#EventRecord` envelope. Envelope fields are owned there and are not restated here; the event's `payload_schema_id` selects the project-artifact payload schema, and that payload MUST include:

ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, Primitive:Seglog

- `artifact_id`
- `artifact_type`
- `logical_path`
- `content_bytes`
- `content_hash`
- Correlation fields for traceability:
  - `session_id`
  - `agent_id`

The artifact event's time is the envelope's `occurred_at_utc` and `persisted_at_utc`, and the artifact payload schema's version is the envelope's `payload_schema_id`; this section defines no `schema_version` and no `ts` of its own.

Field semantics (normative):

- `logical_path` MUST be workspace-root relative (for example `.puppet-master/project/plan_graph/index.json`).
- `content_bytes` is the full artifact payload bytes, stored as binary and never as inline base64 (inline base64 is an admission error, SP-337). Amended 2026-10-31 (DL-270): a payload of 16 KiB or less may sit inline in the record; a larger one is held in the BLAKE3 content-addressed payload store and the record carries a payload reference (SP-337). `content_hash` stays the SHA-256 of the bytes and still matches the materialized file.
- `content_hash` is the SHA-256 of `content_bytes` (hex) and MUST match the materialized file bytes.
- Filesystem export MUST be reconstructible by replaying seglog events keyed by `logical_path`.

ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, Primitive:Seglog

### 8.2 Canonical `artifact_type` values (Project Plan Package)

- `requirements` → `.puppet-master/project/requirements.md`
- `contracts_pack` → `.puppet-master/project/contracts/**` (including required `contracts/index.json`)
- `plan_human` → `.puppet-master/project/plan.md`
- `plan_graph_index` → `.puppet-master/project/plan_graph/index.json`
- `plan_graph_node` → `.puppet-master/project/plan_graph/nodes/<node_id>.json`
- `plan_graph_edges` → `.puppet-master/project/plan_graph/edges.json` (optional)
- `plan_graph_monolith` → `.puppet-master/project/plan_graph/exports/plan_graph.monolithic.json` (optional; non-canonical derived export)
- `acceptance_manifest` → `.puppet-master/project/acceptance_manifest.json`
- `auto_decisions` → `.puppet-master/project/auto_decisions.jsonl`
- `ui_wiring_matrix` → `.puppet-master/project/ui/wiring_matrix.json` (optional GUI)
- `ui_command_catalog` → `.puppet-master/project/ui/ui_command_catalog.json` (optional GUI)
- `auditor_cycle_report` / legacy `validation_pass_report` → `.puppet-master/project/validation/auditor_cycle_<N>_report.json` (legacy imports/exports may also expose `.puppet-master/project/validation/pass_<N>_report.json`; Pass 1 / Pass 2 / Pass 3 are compatibility aliases only; see [§10](#auditor-cycle-report-lineage) for lineage, History/Ledger, and export requirements)
- `requirements_quality_report` → `.puppet-master/project/traceability/requirements_quality_report.json` (derived verification output; see §11)
- `requirements_coverage_json` → `.puppet-master/project/traceability/requirements_coverage.json` (derived verification output; see §11)
- `requirements_coverage_md` → `.puppet-master/project/traceability/requirements_coverage.md` (derived verification output; see §11)
- `quickstart_md` → `.puppet-master/project/quickstart.md` (optional derived human convenience output; see §12)

## 9. Acceptance criteria (validator requirements)

A validator MUST be able to verify, at minimum:

ContractRef: Gate:GATE-001, Gate:GATE-005, Gate:GATE-009, ContractName:Plans/Project_Output_Artifacts.md

1) **Sharded graph validity (canonical headless input)**
   - `.puppet-master/project/plan_graph/index.json` validates (`pm.project-plan-graph-index.v1`)
   - all `nodes[].path` resolve to `plan_graph/nodes/<node_id>.json`
   - `entrypoints` refer to existing node IDs
2) **Shard integrity**
   - each `nodes[].sha256` matches the referenced node shard bytes
3) **Contract reference validity (DRY)**
   - `.puppet-master/project/contracts/index.json` validates (`pm.project_contracts_index.schema.v1`)
   - every `ProjectContract:*` referenced by any node `contract_refs` resolves via `contracts/index.json`
4) **Acceptance coverage**
   - `.puppet-master/project/acceptance_manifest.json` validates (`pm.acceptance_manifest.schema.v1`)
   - each node’s `acceptance[].check_id` is present in the manifest under that node
   - acceptance checks include relevant `ProjectContract:*` references via `contract_refs`
5) **Seglog hash matches**
   - seglog `content_hash` matches the SHA-256 of the materialized artifact bytes for each `logical_path`
   - plan graph shard hashes in `index.json` (`nodes[].sha256`) match the same materialized bytes
6) **Headless orchestration from sharded plan graph**
   - orchestration can run headless from `plan_graph/index.json` + referenced node shards alone
   - no dependency on `plan.md`, GUI artifacts, or optional monolithic exports for ordering/policy enforcement

ContractRef: Gate:GATE-001, Gate:GATE-005, Gate:GATE-009

7) **Optional derived export consistency (if present)**
   - `.puppet-master/project/plan_graph/exports/plan_graph.monolithic.json` validates (`pm.project-plan-graph.v1`)
   - it is consistent with the canonical sharded graph (same node IDs, same node fields, same `entrypoints`)

8) **Auditor validation loop artifact completeness (see [§10](#auditor-cycle-report-lineage))**
   - One or more Auditor cycle report events exist in seglog for each validation sweep run, sharing the same `workflow_run_id` and recording audit, bounded repair, re-audit, and certified or critical-block terminal state
   - Legacy `validation_pass_report`, `pass_number`, and Pass 1 / Pass 2 / Pass 3 names may be mirrored only as compatibility aliases for import/export/search with `compatibility_only: true` and `cycle_report_ref`
   - Certification-cycle `changes_applied_summary` contains no write-protected artifact paths (no requirements.md, plan.md); derived outputs such as `quickstart.md` may be regenerated
   - All Auditor cycle report `content_hash` values match the SHA-256 of their `content_bytes`
   - For each Auditor cycle report, `provider` and `model` match the resolved Auditor validation loop provider/model from sweep start (`Plans/assistant-chat-design.md §26`, `Plans/Models_System.md`)
   - Reports come from a deterministic, headless Auditor loop with no human approval gates inside the audit/repair/re-audit loop (`Plans/assistant-chat-design.md §26`)

9) **Post-loop artifact finality**
   - The canonical `.puppet-master/project/**` artifact tree validated by this document MUST represent the post-sweep artifact set after bounded Auditor repair and certification/block disposition for the associated `workflow_run_id`
   - Validator hash checks apply to post-loop corrected bytes, not pre-sweep intermediates
ContractRef: SchemaID:pm.project-plan-graph-index.v1, ContractName:Plans/Project_Output_Artifacts.md

10) **Traceability output integrity (see §11)**
    - `.puppet-master/project/traceability/requirements_quality_report.json` validates against `Plans/requirements_quality_report.schema.json` (`pm.requirements_quality_report.schema.v1`)
    - `.puppet-master/project/traceability/requirements_coverage.json` validates against `Plans/requirements_coverage.schema.json` (`pm.requirements_coverage.schema.v1`)
    - `summary.total_requirements` == `len(requirements[])`
    - `summary.covered` + `summary.partially_covered` + `summary.uncovered` == `summary.total_requirements`
    - `len(uncovered_requirements[])` == `summary.uncovered`
    - `len(orphaned_node_requirement_refs[])` == `summary.orphaned_refs`
    - `len(uncovered_acceptance[])` == `summary.uncovered_acceptance_count`
    - `requirements_coverage.md` requirement ID lists match `requirements_coverage.json` exactly
11) **Quickstart integrity (if present — see §12)**
    - `.puppet-master/project/quickstart.md` is derived convenience output only
    - orchestration, planning, and validator correctness MUST NOT depend on `quickstart.md`
    - each executable command line in `quickstart.md` MUST exist verbatim in `.puppet-master/project/acceptance_manifest.json` (`nodes[].checks[].commands[].cmd`)
    - `quickstart.md` command count MUST be <= 20 and file size MUST be <= 16384 bytes

ContractRef: SchemaID:pm.requirements_quality_report.schema.v1, SchemaID:pm.requirements_coverage.schema.v1, SchemaID:pm.acceptance_manifest.schema.v1, Gate:GATE-011, ContractName:Plans/Project_Output_Artifacts.md

<a id="auditor-cycle-report-lineage"></a>

**10. Auditor cycle report lineage**

Auditor cycle reports remain upstream governance artifacts, and they require strong lineage into execution and artifact history. `auditor_cycle_report` is the canonical artifact family for active validation-loop results. `validation_pass_report` is a legacy artifact family name for requirements-quality lineage only; every legacy mirror must carry `compatibility_only: true` and `cycle_report_ref`, and it is not a user-facing validation-pass model setting. New plans-to-code audit, verification, certification, quality-gate, and evidence-review model routing uses Auditor Model semantics.

Required lineage fields include:
- `project_id`
- `wizard_id?`
- `thread_id?`
- `phase_plan_ref?`
- staged bundle refs
- `requirements_quality_report_ref?`
- promoted artifact refs
- `workflow_run_id`
- requested/effective runtime identity snapshot refs when a provider/model executed the pass
- `effective_account_id?`
- `execution_role`
- launched `run_id?` when execution later starts from the validated output

ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Runtime_Artifacts_Panel.md

Rules:
- Auditor cycle reports and legacy pass-report compatibility mirrors do not become runtime attempts
- Auditor validation reports must be traceable both backward to planning/wizard state and forward to launched execution when that bridge exists
- Auditor cycle reports remain first-class records in History/Ledger and first-class export members in manifests; legacy pass-report mirrors are export/search compatibility rows only

ContractRef: ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/Decision_Policy.md, ContractName:Plans/Contracts_V0.md

ContractRef: Plans/Contracts_V0.md#3.3 Requirements quality events, Plans/assistant-chat-design.md#26. Auditor Audit-To-Repair Loop Model/Provider Settings (Invariant Sweep) And Loop Specification

Required canonical fields:
- auditor_cycle_report
- cycle_report_ref
- compatibility_only
- pass_number
- pass_name
- pass_verdict
- verdict_reason
- staged_bundle_ref

Compatibility mirror terms and values:
- validation_pass_report
- pass_number
- pass_name
- pass_verdict
- verdict_reason
- staged_bundle_ref
- skipped

Behavioral rules:
- Auditor cycle reports remain upstream artifacts.
- Legacy validation pass reports are compatibility mirrors only and must bridge to the canonical Auditor cycle through `cycle_report_ref`.
- Report records must bridge into launchable execution through explicit lineage fields when that bridge exists.

Permission carry-through:
- effective runtime/account identity must survive from pass report into downstream execution handoff
## 11. Traceability outputs

This section defines the **normative generation rules and integrity requirements** for derived verification outputs under `.puppet-master/project/traceability/`. These files are:
- **derived** (not planning inputs)
- **non-canonical** with respect to planning decisions
- **canonical** with respect to verification outputs (requirements quality + coverage reports)

ContractRef: SchemaID:pm.requirements_quality_report.schema.v1, SchemaID:pm.requirements_coverage.schema.v1, SchemaID:pm.project-plan-node.v1, SchemaID:pm.acceptance_manifest.schema.v1, Gate:GATE-011

### 11.1 `traceability/requirements_quality_report.json` (machine-readable)

- Path: `.puppet-master/project/traceability/requirements_quality_report.json`
- Schema: `Plans/requirements_quality_report.schema.json` (`pm.requirements_quality_report.schema.v1`)
- This artifact is derived from requirements quality analysis and is verification-canonical (non-canonical for planning decisions).

ContractRef: SchemaID:pm.requirements_quality_report.schema.v1

### 11.2 `traceability/requirements_coverage.json` (machine-readable)

- Path: `.puppet-master/project/traceability/requirements_coverage.json`
- Schema: `Plans/requirements_coverage.schema.json` (`pm.requirements_coverage.schema.v1`)

ContractRef: SchemaID:pm.requirements_coverage.schema.v1

**Generation procedure (normative; executed in order):**

#### Step 1 — Requirements source: `.puppet-master/project/requirements.md`

- Requirement ID extraction rule: any line matching  
  `^\s*[-*]?\s*(FR-[0-9]{3,}|NFR-[0-9]{3,}|REQ-[0-9]{3,})\b`  
  OR a heading matching  
  `^#+\s*(FR-[0-9]{3,}|NFR-[0-9]{3,}|REQ-[0-9]{3,})\b`
- The **first capture group** is the requirement ID; the remainder of the line (trimmed) is the description.
- The extracted ID set is the **authoritative set of known requirements** for this coverage run.
- Each extracted requirement is recorded in `requirements[]` with initial `node_ids: []`, `acceptance_check_ids: []`, `coverage_status: "uncovered"`.

ContractRef: SchemaID:pm.requirements_coverage.schema.v1

#### Step 2 — Node `requirement_refs` source: `.puppet-master/project/plan_graph/nodes/*.json`

- Each node shard (schema: `pm.project-plan-node.v1`) MAY contain an optional `requirement_refs: string[]` field.
- For each `req_id` in a node's `requirement_refs`:
  - If `req_id` appears in the requirements set from Step 1: add the node's `node_id` to that requirement's `node_ids[]`.
  - If `req_id` does NOT appear in the requirements set: record it in `orphaned_node_requirement_refs[]` as  
    `{ "req_id": "<req_id>", "node_id": "<node_id>", "reason": "req_id_not_in_requirements_md" }`.

ContractRef: SchemaID:pm.project-plan-node.v1

#### Step 3 — Acceptance mapping source: `.puppet-master/project/acceptance_manifest.json`

- Each acceptance check entry MUST declare `req_id` when that check is intended to provide requirement coverage evidence.
- If `req_id` exists in the requirements set, add the check's `check_id` to that requirement's `acceptance_check_ids[]`.
- Checks with no `req_id` are allowed, but they do not contribute to requirements coverage.

ContractRef: SchemaID:pm.acceptance_manifest.schema.v1, Gate:GATE-011, ContractName:Plans/Project_Output_Artifacts.md

- Schema: `pm.acceptance_manifest.schema.v1`.
- For each acceptance check that contains a `req_id` field: if `req_id` exists in the Step 1 requirements set, add the check's ID to that requirement's `acceptance_check_ids[]`.
- Checks with no `req_id` field are not included in coverage mapping (this is not an error).
- Acceptance checks with a `req_id` that does not appear in the requirements set MUST be ignored for `uncovered_acceptance[]` computation (schema semantics for `uncovered_acceptance[]` are requirement-centric, not unknown-check-centric).

ContractRef: SchemaID:pm.acceptance_manifest.schema.v1, ContractName:Plans/Project_Output_Artifacts.md

#### Coverage status determination (normative)

For each requirement in `requirements[]`:

| Condition | `coverage_status` |
|-----------|-------------------|
| `len(node_ids) >= 1` AND `len(acceptance_check_ids) >= 1` | `"covered"` |
| `len(node_ids) >= 1` AND `len(acceptance_check_ids) == 0` | `"partially_covered"` |
| `len(node_ids) == 0` | `"uncovered"` |

#### `uncovered_acceptance[]` population rule (normative; schema-aligned)

After coverage statuses are computed, `uncovered_acceptance[]` MUST contain exactly the requirements where:
- `len(node_ids) >= 1`
- `len(acceptance_check_ids) == 0`

ContractRef: SchemaID:pm.requirements_coverage.schema.v1, ContractName:Plans/Project_Output_Artifacts.md

Each entry MUST be:
`{ "req_id": "<req_id>", "node_ids": [ ... ], "reason": "no_acceptance_check_maps_to_this_requirement" }`.

ContractRef: SchemaID:pm.requirements_coverage.schema.v1, ContractName:Plans/requirements_coverage.schema.json

#### Summary block (normative)

The `summary` object MUST be computed after all three steps:

- `total_requirements`: `len(requirements[])`
- `covered`: count of requirements with `coverage_status == "covered"`
- `partially_covered`: count of requirements with `coverage_status == "partially_covered"`
- `uncovered`: count of requirements with `coverage_status == "uncovered"`
- `orphaned_refs`: `len(orphaned_node_requirement_refs[])`
- `uncovered_acceptance_count`: `len(uncovered_acceptance[])`
ContractRef: SchemaID:pm.requirements_coverage.schema.v1, ContractName:Plans/Project_Output_Artifacts.md

### 11.3 `traceability/requirements_coverage.md` (human-readable)

- Path: `.puppet-master/project/traceability/requirements_coverage.md`

The Markdown file MUST:

1. Be **regenerated deterministically from `requirements_coverage.json`** (not separately edited).
2. **Match all counts and IDs** from `requirements_coverage.json` exactly.
ContractRef: SchemaID:pm.requirements_coverage.schema.v1, ContractName:Plans/Project_Output_Artifacts.md
3. Include, at minimum:
   - A summary table with covered / partially covered / uncovered counts.
   - A list or table of **covered** requirements (IDs + descriptions).
   - A list or table of **partially covered** requirements (IDs + descriptions; note: planned but not acceptance-tested).
   - A list or table of **uncovered** requirements (IDs + descriptions).
   - A list of **orphaned node `requirement_refs`** (req_ids referenced by nodes but not present in requirements.md).
   - A list of **uncovered acceptance requirements** (requirements with node coverage but no mapped acceptance checks).

### 11.4 Integrity requirements (normative; verifier MUST enforce)

The verifier MUST enforce all of the following checks deterministically:
ContractRef: SchemaID:pm.requirements_quality_report.schema.v1, SchemaID:pm.requirements_coverage.schema.v1, ContractName:Plans/Project_Output_Artifacts.md

1. `summary.total_requirements` == `len(requirements[])` — ContractRef: SchemaID:pm.requirements_coverage.schema.v1
2. `summary.covered` + `summary.partially_covered` + `summary.uncovered` == `summary.total_requirements`
3. `len(uncovered_requirements[])` == `summary.uncovered`
4. `len(orphaned_node_requirement_refs[])` == `summary.orphaned_refs`
5. `len(uncovered_acceptance[])` == `summary.uncovered_acceptance_count`
6. Every `req_id` in `uncovered_requirements[]` appears in `requirements[]` with `coverage_status == "uncovered"`
7. `requirements_coverage.md` requirement ID lists MUST match `requirements_coverage.json` exactly (verified by extracting IDs from the Markdown and comparing to the JSON) — ContractRef: SchemaID:pm.requirements_coverage.schema.v1
8. `requirements_coverage.json` MUST validate against `Plans/requirements_coverage.schema.json` (`pm.requirements_coverage.schema.v1`) — ContractRef: SchemaID:pm.requirements_coverage.schema.v1, Gate:GATE-011
9. `requirements_quality_report.json` MUST validate against `Plans/requirements_quality_report.schema.json` (`pm.requirements_quality_report.schema.v1`) — ContractRef: SchemaID:pm.requirements_quality_report.schema.v1

ContractRef: SchemaID:pm.requirements_quality_report.schema.v1, SchemaID:pm.requirements_coverage.schema.v1, SchemaID:pm.project-plan-node.v1, SchemaID:pm.acceptance_manifest.schema.v1, Gate:GATE-011

### 11.5 Seglog persistence (traceability outputs)

Traceability outputs MUST be persisted to seglog as `artifact_type` values `requirements_quality_report`, `requirements_coverage_json`, and `requirements_coverage_md` (see §8.2) following the standard seglog field contract (§8.1). The filesystem files under `.puppet-master/project/traceability/` are regenerable from seglog.

ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, Primitive:Seglog

## 12. Optional derived `quickstart.md` contract (human convenience only)

- Path: `.puppet-master/project/quickstart.md`
- Classification: derived convenience output; non-canonical for planning and orchestration.
- AI correctness, planning correctness, and validator correctness MUST NOT depend on `quickstart.md`.

ContractRef: ContractName:Plans/Project_Output_Artifacts.md, SchemaID:pm.acceptance_manifest.schema.v1

### 12.1 Deterministic generation rules (normative)

`quickstart.md` MUST be generated deterministically from `.puppet-master/project/acceptance_manifest.json` using the following rules:

ContractRef: SchemaID:pm.acceptance_manifest.schema.v1, ContractName:Plans/Project_Output_Artifacts.md

1. **Verbatim source of truth:** command text comes only from `nodes[].checks[].commands[].cmd`.
2. **Allowed command set:** the allowed set is exactly the set of manifest `cmd` strings (no synthesis, normalization, aliasing, interpolation, or reformatting).
3. **Verbatim membership:** every executable command line emitted in `quickstart.md` MUST exist verbatim in the acceptance manifest command set.
4. **Deterministic ordering:** commands are emitted in manifest traversal order: `nodes[]` order, then `checks[]` order, then `commands[]` order.
5. **Deterministic defaults:** `max_commands = 20`; `max_file_size_bytes = 16384`.
6. **Deterministic truncation:** when command count or byte-size limits are reached, generation stops at the last fully included command and appends this exact note line:  
   `... truncated; see .puppet-master/project/acceptance_manifest.json for complete checks`

ContractRef: SchemaID:pm.acceptance_manifest.schema.v1, ContractName:Plans/Project_Output_Artifacts.md

### 12.2 Validation rules (normative)

If `quickstart.md` is present, validator checks MUST enforce:
- file size <= `16384` bytes,
- executable command count <= `20`,
- each executable command appears verbatim in `.puppet-master/project/acceptance_manifest.json` (`nodes[].checks[].commands[].cmd`),
- no command appears that is absent from the manifest command set.

ContractRef: SchemaID:pm.acceptance_manifest.schema.v1, ContractName:Plans/Project_Output_Artifacts.md

## Change Summary

- 2026-02-27: Updated §2.3 to declare `.docset/` canonical packaging convention and pointer stub behavior for large Markdown/text artifacts; re-asserted plan graph sharded JSON contract unchanged. Cross-ref: `Plans/Document_Packaging_Policy.md §7`.
- 2026-02-25: Added required derived verification contract for `.puppet-master/project/traceability/requirements_quality_report.json` (schema: `pm.requirements_quality_report.schema.v1`), added optional derived `.puppet-master/project/quickstart.md` contract, added deterministic quickstart generation/validation rules, aligned requirements coverage generation rules with `Plans/requirements_coverage.schema.json` (`orphaned_node_requirement_refs[].reason` sentinel and schema-aligned `uncovered_acceptance[]` semantics), updated validator acceptance checks, and clarified certification-cycle write-protection interaction (requirements/plan protected; quickstart may be regenerated as derived output).
- 2026-07-24: Added §11 Traceability outputs (requirements_coverage.json + requirements_coverage.md under `.puppet-master/project/traceability/`); added item 9 in §2 required artifact set; added `traceability/` to §2.1 staging tree; added `requirements_coverage_json` and `requirements_coverage_md` `artifact_type` values to §8.2; added acceptance criterion item 10 in §9. ContractRefs: SchemaID:pm.requirements_coverage.schema.v1, SchemaID:pm.project-plan-node.v1, SchemaID:pm.acceptance_manifest.schema.v1, Gate:GATE-011.
- 2026-06-18: Retired fixed Pass 1 / Pass 2 / Pass 3 model settings for validation reports; provider/model parity now points to the single Auditor validation loop setting resolved at sweep start.
- 2026-02-25: Hardened validation sweep acceptance contracts: added provider/model-to-settings linkage later superseded by the single Auditor validation loop, deterministic/headless sweep provenance requirement, post-loop artifact finality requirement, and fixed `unresolved_findings[]` naming in the certification-cycle write-protection invariant.
- 2026-02-25: Added legacy `validation_pass_report` artifact typing in §8.2 and the §10 validation-pass artifact lineage section, including execution-bridge lineage and validation-sweep acceptance requirements. That section now carries the title Auditor cycle report lineage, with validation-pass rows retained only as compatibility mirrors.
- 2026-02-24: Locked decision: user-project plan graph is **sharded-only**; canonical entrypoint is `.puppet-master/project/plan_graph/index.json`; monolithic export (if materialized) lives at `.puppet-master/project/plan_graph/exports/plan_graph.monolithic.json`.
- 2026-02-24: Marked `.puppet-master/project/plan_graph/exports/plan_graph.monolithic.json` as an **optional, non-canonical** derived export (may be generated, but must not be required; path was previously `.puppet-master/project/plan_graph.json`).
- 2026-02-24: Replaced this document to be the canonical SSOT for user-project **Project Plan Package** outputs under `.puppet-master/project/**`.
- 2026-02-24: Defined seglog canonical persistence as the source of truth (filesystem is staging/export/cache only) with required artifact-event fields.
- 2026-02-24: Tightened DRY rules: node shards reference `ProjectContract:*`; acceptance manifest references node IDs + contract refs; repeated prose must point to contract pack canon.
- 2026-02-24: Aligned terminology/field names with existing schemas in `Plans/` (graph index/node, contracts index, acceptance manifest, auto decisions).

## Runtime Evidence and Degradation Artifact Addendum (2026-03-08)
Runtime evidence projections remain downstream consumers of the storage-owned receipt packet.

### validation artifact lineage
Required fields:
- `auditor_cycle_report`
- `workflow_run_id`
- `pass_verdict`
- `phase_plan_ref`
- `requirements_quality_report_ref`
- legacy `validation_pass_report` mirror only when `compatibility_only: true` and `cycle_report_ref` points to the canonical Auditor cycle report

Rules:
- Validation lineage stays concrete and inspectable.
- Auditor cycle reports remain upstream artifacts rather than local replacement identifiers; legacy pass-report mirrors are compatibility/export rows only.

## Owner / Consumer Map

This source-preserving standardization keeps the owner and consumer boundaries stated in the original document body. During this batch, `Plans/Project_Output_Artifacts.md` remains the owner doc for the behavior described by its preserved sections, while cross-doc ownership follows the ContractRefs and boundary notes already present in the original text.

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## PlanUnits

### POA-002 - Project Plan Package SSOT And Anti-Duplication

```yaml
plan_unit_id: POA-002
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Plans/Project_Output_Artifacts.md is the SSOT for user-project Project Plan Package outputs staged under .puppet-master/project/**, including artifact paths, sharding rules, seglog canonical persistence, DRY contract-referenced sharded headless graph requirements, and optional non-canonical derived exports.
gui_related: false
gui_classification_reason: This unit defines canonical package authority and storage semantics rather than visual presentation.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
  - "Project Plan Package SSOT And Anti-Duplication remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, owner boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
  - "The sharded graph is the package’s canonical headless execution input. The human-readable plan remains a separate required view."
  - "A missing staged graph shard can be materialized again from the canonical seglog by replaying the events for its logical_path."
  - "Headless graph execution does not require the optional monolithic export."
  - "When materialized, user-project package outputs are staged under .puppet-master/project/**. Consumer plan documents refer to the Project Output Artifacts owner for the package’s path and sharding rules."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: project_output_artifact_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0001
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0002
preserved_exact_tokens:
  - "Puppet Master — User-Project Project Plan Package Outputs (SSOT)"
  - ".puppet-master/project/**"
  - "seglog canonical persistence"
  - "sharded-only plan graph"
  - "optional, non-canonical"
negative_constraints:
  - "Do not duplicate: This file is the SSOT for artifact paths and sharding rules; other docs should link here instead of repeating them."
preserved_contractrefs: []
owner_hints:
  - Plans/Project_Output_Artifacts.md
```

### POA-003 - Runtime Artifacts Boundary

```yaml
plan_unit_id: POA-003
unit_type: constraint
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Project Plan Package artifacts are distinct from GUI Runtime Artifacts; optional runtime-analysis exports are projections of canonical runtime identities, and debug/runtime targets bind to the package only through explicit project/session/runtime identity.
gui_related: true
gui_classification_reason: This unit preserves the GUI Artifacts panel boundary and user-visible runtime artifact distinctions.
split_recommended: false
depends_on:
  - POA-002
unblocks: []
acceptance_criteria:
  - "Runtime Artifacts Boundary remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "Runtime artifact GUI panel semantics remain distinct from Project Plan Package outputs."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: project_runtime_artifact_conflation
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: constraint
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0003
preserved_exact_tokens:
  - "Runtime Artifacts (GUI panel) — distinct from this document"
  - "runtime_artifact.*"
  - "artifacts_index:v1:{project_id}"
  - "Plans/Runtime_Artifacts_Panel.md"
  - "scheduler_pass_id"
  - "attempt_id"
  - "safe_point_id"
  - "remediation_root_id"
  - "project_id"
  - "dev_session_id"
  - "/browser"
negative_constraints:
  - "Do not conflate the two: Project Plan Package = user-project deliverables; Runtime Artifacts = agent-run outputs in the Artifacts panel."
preserved_contractrefs: []
owner_hints:
  - Plans/Project_Output_Artifacts.md
  - Plans/Runtime_Artifacts_Panel.md
```

### POA-004 - Project Artifact Event Identity And Registration Gaps

```yaml
plan_unit_id: POA-004
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Project artifact events, Auditor cycle reports, and legacy pass-report compatibility mirrors must align to EventRecord-level identity, register missing artifact and event families, and resolve report lineage across project, run, thread, wizard, account, provider, model, and later launched run identity.
gui_related: false
gui_classification_reason: This unit defines artifact/event identity and lineage requirements rather than visual presentation.
split_recommended: false
depends_on:
  - POA-003
unblocks: []
acceptance_criteria:
  - "Project Artifact Event Identity And Registration Gaps remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "Artifact event identity remains aligned to EventRecord-level lineage before downstream export or handoff claims."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: project_artifact_lineage_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0004
preserved_exact_tokens:
  - "validation_pass_report.pass_verdict"
  - "skipped"
  - "project/run/thread/wizard/account"
  - "glossary"
  - "evidence/<node_id>.json"
  - "live.*"
  - "memory.gist"
  - "memory.gist.*"
  - "cmd.*"
  - "/permissions"
  - "project_id"
  - "workflow_run_id"
  - "run_id"
  - "provider"
  - "model"
negative_constraints:
  - "Weak validation-pass identity must block downstream export, History/Ledger, or run-handoff claims until lineage is explicit."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/storage-plan.md"
owner_hints:
  - Plans/Project_Output_Artifacts.md
  - Plans/Runtime_Artifacts_Panel.md
  - Plans/storage-plan.md
```

### POA-005 - Identity-Native Artifact Opening And Navigation Boundary

```yaml
plan_unit_id: POA-005
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Artifact opening and navigation must be identity-native, supporting generated and staged artifacts before backing paths exist while preserving project/run-aware resolver metadata for FileManager, Runtime Artifacts, ledger/history/search, and attempt-scoped evidence views.
gui_related: true
gui_classification_reason: This unit preserves artifact opening and navigation behavior visible through FileManager, Runtime Artifacts, ledger, history, search, and attempt views.
split_recommended: false
depends_on:
  - POA-004
unblocks: []
acceptance_criteria:
  - "Identity-Native Artifact Opening And Navigation Boundary remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "Generated and runtime artifact opens remain identity-native rather than path-only."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: artifact_open_identity_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0004
preserved_exact_tokens:
  - "OpenFile { path: PathBuf }"
  - "OpenArtifact"
  - "evidence_by_attempt"
  - "artifact-index freshness/degraded fallback"
  - "generated://<artifact_id>"
  - "artifact:<artifact_id>"
  - "artifact_id"
  - "/session"
  - "/node/attempt"
  - "/history/ledger/search"
negative_constraints:
  - "Generated/runtime artifact opens must not be forced through path-only OpenFile { path }."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/storage-plan.md"
owner_hints:
  - Plans/Project_Output_Artifacts.md
  - Plans/FileManager.md
  - Plans/Runtime_Artifacts_Panel.md
```

### POA-006 - Export Trust, Aliasing, And Stable Artifact IDs

```yaml
plan_unit_id: POA-006
unit_type: constraint
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Exported artifact records preserve canonical IDs and refs, disclose or refresh stale/degraded projection trust, keep compatibility aliases subordinate to canonical identities, preserve stable project identity across moves/rebinds, and keep health, activity, and attention distinct.
gui_related: false
gui_classification_reason: This unit defines export identity, trust, aliasing, and project identity constraints rather than visual presentation.
split_recommended: false
depends_on:
  - POA-004
unblocks: []
acceptance_criteria:
  - "Export Trust, Aliasing, And Stable Artifact IDs remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "Exports preserve canonical IDs and trust state without inventing shadow identities."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: artifact_export_identity_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: constraint
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0004
preserved_exact_tokens:
  - "seglog"
  - "JSONL mirror"
  - "stale/degraded"
  - "/degraded"
  - "compatibility aliases"
  - "linked_artifact_id?"
  - "logical_artifact_id?"
  - "/refs"
  - "project health"
  - "project activity"
  - "project attention"
  - "app-default"
  - "/override/effective"
negative_constraints:
  - "Acknowledged concerns must not mask active blocked state."
  - "Exports must not invent shadow IDs, feature-local receipt IDs, artifact-local cost models, or conflate runtime artifacts with Project Plan Package artifacts."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/Runtime_Artifacts_Panel.md, ContractName:Plans/storage-plan.md"
compatibility_only_notes:
  - "Event aliasing discipline applies to artifact event families: compatibility aliases may exist only as declared aliases to canonical event/artifact types, never as independent persistence identities."
owner_hints:
  - Plans/Project_Output_Artifacts.md
  - Plans/storage-plan.md
```

### POA-007 - Seglog Canonical Persistence And Filesystem Staging

```yaml
plan_unit_id: POA-007
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Project Plan Package artifacts are canonical in seglog; filesystem materialization under .puppet-master/project/** is staging/export/cache and must be regenerable with byte-identical hash verification.
gui_related: false
gui_classification_reason: This unit defines persistence and staging semantics rather than visual presentation.
split_recommended: false
depends_on:
  - POA-002
unblocks: []
acceptance_criteria:
  - "Seglog Canonical Persistence And Filesystem Staging remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "Filesystem materialization remains staging/export/cache rather than canonical storage."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: canonical_persistence_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0005
preserved_exact_tokens:
  - "seglog"
  - "usage_event"
  - "usage_event_ref"
  - "artifact_id"
  - "logical_path"
  - ".puppet-master/project/**"
  - "GATE-001"
negative_constraints:
  - "usage_event is not a rename target for seglog references; usage_event_ref never replaces artifact_id, logical_path, or seglog event identity."
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.project-plan-graph-index.v1, Gate:GATE-001, ContractName:Plans/Project_Output_Artifacts.md"
owner_hints:
  - Plans/Project_Output_Artifacts.md
```

### POA-008 - Required Project Plan Package Artifacts And Verification Outputs

```yaml
plan_unit_id: POA-008
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Puppet Master must persist the required Project Plan Package artifact set canonically in seglog, with sharded graph paths, required traceability outputs, optional non-canonical quickstart, and a staging tree matching the listed paths.
gui_related: false
gui_classification_reason: This unit defines required artifact outputs and verification files rather than visual presentation.
split_recommended: false
depends_on:
  - POA-007
unblocks: []
acceptance_criteria:
  - "Required Project Plan Package Artifacts And Verification Outputs remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "The required artifact set and staging tree remain aligned to the Project Plan Package SSOT."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: project_package_artifact_omission
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0006
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0007
preserved_exact_tokens:
  - "requirements.md"
  - "contracts/"
  - "plan.md"
  - "plan_graph/"
  - "index.json"
  - "nodes/<node_id>.json"
  - "acceptance_manifest.json"
  - "auto_decisions.jsonl"
  - "requirements_quality_report.json"
  - "requirements_coverage.json"
  - "requirements_coverage.md"
  - "quickstart.md"
negative_constraints:
  - "AI correctness and validator correctness must not depend on quickstart.md."
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.requirements_quality_report.schema.v1, SchemaID:pm.requirements_coverage.schema.v1, Gate:GATE-011, ContractName:Plans/Project_Output_Artifacts.md"
owner_hints:
  - Plans/Project_Output_Artifacts.md
```

### POA-009 - Optional GUI Artifact Pair Trigger

```yaml
plan_unit_id: POA-009
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  If the generated project includes interactive GUI surfaces dispatching UICommand IDs, Puppet Master emits both GUI artifacts; when no interactive GUI surface is in scope, both may be absent.
gui_related: true
gui_classification_reason: This unit governs optional GUI wiring and command catalog artifacts for generated interactive GUI surfaces.
split_recommended: false
depends_on:
  - POA-008
unblocks: []
acceptance_criteria:
  - "Optional GUI Artifact Pair Trigger remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "Interactive GUI output emits both optional GUI artifacts or neither when no interactive GUI surface is in scope."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: gui_artifact_pair_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0006
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0007
preserved_exact_tokens:
  - "Optional (GUI)"
  - ".puppet-master/project/ui/wiring_matrix.json"
  - ".puppet-master/project/ui/ui_command_catalog.json"
  - "UICommand"
negative_constraints:
  - "A project MUST NOT emit only one of the two GUI artifacts."
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.requirements_quality_report.schema.v1, SchemaID:pm.requirements_coverage.schema.v1, Gate:GATE-011, ContractName:Plans/Project_Output_Artifacts.md"
owner_hints:
  - Plans/Project_Output_Artifacts.md
```

### POA-010 - Non-Canonical Execution Workspace Sidecar

```yaml
plan_unit_id: POA-010
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Execution-time Attempt Journal, Parent Summary, AGENTS, and iteration artifacts live in the non-canonical workspace sidecar, while .puppet-master/project/** remains package staging and .puppet-master/state/** remains reserved for project-local runtime state.
gui_related: false
gui_classification_reason: This unit defines execution workspace and storage boundaries rather than visual presentation.
split_recommended: false
depends_on:
  - POA-007
unblocks: []
acceptance_criteria:
  - "Non-Canonical Execution Workspace Sidecar remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - ".puppet-master/workspace/** remains non-canonical sidecar storage."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: canonical_workspace_boundary_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0008
preserved_exact_tokens:
  - ".puppet-master/workspace/<project>/<phase>/<task>/<subtask>/"
  - "Attempt Journal"
  - "Parent Summary"
  - ".puppet-master/state/**"
  - "AGENTS.md"
  - "Promotion rules"
  - "AGENTS.md lightness budgets"
negative_constraints:
  - ".puppet-master/workspace/** remains the non-canonical execution sidecar and must not be repurposed as canonical storage."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/Contracts_V0.md#AttemptJournal, ContractName:Plans/Contracts_V0.md#ParentSummary, ContractName:Plans/agent-rules-context.md#FeatureSpecVerbatim"
  - "ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Project_Output_Artifacts.md"
  - "ContractRef: ContractName:Plans/Contracts_V0.md#PromotionRules, ContractName:Plans/Contracts_V0.md#AgentsMdLightEnforcement"
owner_hints:
  - Plans/Project_Output_Artifacts.md
  - Plans/Contracts_V0.md
  - Plans/storage-plan.md
```

### POA-011 - Document Set Packaging Trigger And Pointer Stub

```yaml
plan_unit_id: POA-011
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Markdown/text artifacts under .puppet-master/** that reach packaging triggers become adjacent .docset/ Document Sets per policy, with the original path retained as a deterministic derived pointer stub.
gui_related: true
gui_classification_reason: This unit preserves Document Set packaging behavior for user-visible Markdown/text artifacts and pointer stubs.
split_recommended: false
depends_on:
  - POA-008
unblocks: []
acceptance_criteria:
  - "Document Set Packaging Trigger And Pointer Stub remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "Packaging trigger behavior remains aligned to Document Packaging Policy and Gate:GATE-014."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: document_set_packaging_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0009
preserved_exact_tokens:
  - "Plans/Document_Packaging_Policy.md"
  - ".docset/"
  - ".puppet-master/project/requirements.md.docset/"
  - "deterministic pointer stub"
  - "Gate:GATE-014"
negative_constraints: []
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/Document_Packaging_Policy.md, Gate:GATE-014, SchemaID:pm.project-plan-graph-index.v1"
  - "ContractRef: ContractName:Plans/Document_Packaging_Policy.md#7, Gate:GATE-014"
owner_hints:
  - Plans/Project_Output_Artifacts.md
  - Plans/Document_Packaging_Policy.md
```

### POA-012 - Packaged Document Set Canonical Members And No Recursion

```yaml
plan_unit_id: POA-012
unit_type: constraint
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Packaged Document Sets make index, manifest, shards, and evidence canonical for the logical artifact while the original path remains only a derived pointer stub; sharded plan graph identity remains unchanged.
gui_related: false
gui_classification_reason: This unit defines packaging output and recursion constraints rather than visual presentation.
split_recommended: false
depends_on:
  - POA-011
unblocks: []
acceptance_criteria:
  - "Packaged Document Set Canonical Members And No Recursion remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "Generated Document Set contents do not recursively become new packaging inputs."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: document_set_recursion_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: constraint
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0010
preserved_exact_tokens:
  - "<logical_artifact_path>.docset/00-index.md"
  - "manifest.json"
  - "evidence/"
  - "<logical_artifact_path>"
  - "plan_graph/index.json"
  - "nodes/<node_id>.json"
negative_constraints:
  - "Generated .docset/** contents are packaging outputs, not new packaging inputs; verifiers and generators must not recurse and package Document Set members again."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/Document_Packaging_Policy.md#7, Gate:GATE-014"
  - "ContractRef: SchemaID:pm.project-plan-graph-index.v1"
owner_hints:
  - Plans/Project_Output_Artifacts.md
  - Plans/Document_Packaging_Policy.md
```

### POA-013 - Schema Alignment Exact Field Names

```yaml
plan_unit_id: POA-013
unit_type: constraint
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  The listed Puppet Master internal schemas and exact field names are authoritative; this document owns paths, sharding, DRY requirements, and cross-file integrity rules.
gui_related: false
gui_classification_reason: This unit defines schema and field-name requirements rather than visual presentation.
split_recommended: false
depends_on:
  - POA-008
unblocks: []
acceptance_criteria:
  - "Schema Alignment Exact Field Names remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "Exact schema IDs and field names remain stable and are not renamed during implementation."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: schema_field_name_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: constraint
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0011
preserved_exact_tokens:
  - "pm.project-plan-graph-index.v1"
  - "pm.project-plan-node.v1"
  - "pm.project-plan-graph.v1"
  - "pm.project_contracts_index.schema.v1"
  - "pm.acceptance_manifest.schema.v1"
  - "pm.auto_decisions.schema.v1"
  - "pm.requirements_quality_report.schema.v1"
  - "nodes[].path"
  - "nodes[].sha256"
  - "contract_refs"
  - "depends_on"
negative_constraints:
  - "Do not rename fields."
preserved_contractrefs: []
owner_hints:
  - Plans/Project_Output_Artifacts.md
```

### POA-014 - Platform And Project Contract Pack Index Layers

```yaml
plan_unit_id: POA-014
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Internal Platform Contracts are referenced by stable IDs, while generated Project Contracts live in the Project Contract Pack; contracts/index.json is the canonical mapping from ProjectContract:* IDs to kind, path, sha256, and related metadata.
gui_related: false
gui_classification_reason: This unit defines contract layering and project contract index semantics rather than visual presentation.
split_recommended: false
depends_on:
  - POA-013
unblocks: []
acceptance_criteria:
  - "Platform And Project Contract Pack Index Layers remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "Platform Contracts remain referenced rather than embedded in generated user projects."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: contract_pack_index_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0012
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0013
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0014
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0015
preserved_exact_tokens:
  - "Platform Contracts"
  - "Project Contracts"
  - "PolicyRule:*"
  - "SchemaID:*"
  - "ProjectContract:*"
  - ".puppet-master/project/contracts/index.json"
  - "contracts[].contract_id"
  - "contracts[].path"
  - "^ProjectContract:"
  - "pm.project_contracts_index.schema.v1"
negative_constraints:
  - "Platform Contracts are referenced from project artifacts but not embedded verbatim in user projects."
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.project_contracts_index.schema.v1"
  - "ContractRef: SchemaID:pm.project_contracts_index.schema.v1, ContractName:Plans/DRY_Rules.md#7"
owner_hints:
  - Plans/Project_Output_Artifacts.md
  - Plans/DRY_Rules.md
```

### POA-015 - DRY Graph And Acceptance Cross-References

```yaml
plan_unit_id: POA-015
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Node shards and acceptance manifests cross-reference Project Contract IDs instead of duplicating specifications, and human plan.md summaries must point to canonical ProjectContract sources.
gui_related: false
gui_classification_reason: This unit defines DRY graph and acceptance cross-reference rules rather than visual presentation.
split_recommended: false
depends_on:
  - POA-014
unblocks: []
acceptance_criteria:
  - "DRY Graph And Acceptance Cross-References remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "Node shards and acceptance manifests reference contract IDs rather than inlining canonical specifications."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: dry_contract_duplication
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0016
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0017
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0018
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0019
preserved_exact_tokens:
  - "contract_refs"
  - "ProjectContract:*"
  - "acceptance_manifest.json"
  - "nodes[].node_id"
  - "nodes[].checks[].contract_refs"
  - "acceptance[].check_id"
  - "Canonical source: ProjectContract:<...>"
negative_constraints:
  - "Node shards must not repeat or inline the contract pack canonical specifications; use contract_refs instead."
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.project-plan-node.v1, ContractName:Plans/DRY_Rules.md#7"
  - "ContractRef: SchemaID:pm.acceptance_manifest.schema.v1, Gate:GATE-001, ContractName:Plans/Project_Output_Artifacts.md"
  - "ContractRef: ContractName:Plans/DRY_Rules.md#7"
owner_hints:
  - Plans/Project_Output_Artifacts.md
  - Plans/DRY_Rules.md
```

### POA-016 - Autonomous Decision Logging Projection

```yaml
plan_unit_id: POA-016
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Puppet Master applies deterministic defaults autonomously, records valid ambiguities to user-project auto_decisions.jsonl, keeps internal SSOT decisions separate, and supports optional HITL approval-boundary nodes through tool_policy_mode: "ask".
gui_related: false
gui_classification_reason: This unit defines decision logging and autonomy behavior rather than visual presentation.
split_recommended: false
depends_on:
  - POA-007
unblocks: []
acceptance_criteria:
  - "Autonomous Decision Logging Projection remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "User-project decision projections stay separate from internal Plans/auto_decisions.jsonl."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: decision_log_projection_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0020
preserved_exact_tokens:
  - "Plans/Decision_Policy.md"
  - ".puppet-master/project/auto_decisions.jsonl"
  - "Plans/auto_decisions.jsonl"
  - "pm.auto_decisions.schema.v1"
  - "tool_policy_mode: \"ask\""
  - "pm.project-plan-node.v1"
negative_constraints:
  - "Human ambiguity resolution is not required for continued execution; decision logging is traceability, not gating."
preserved_contractrefs:
  - "ContractRef: `PolicyRule:Decision_Policy.md`"
  - "ContractRef: SchemaID:pm.auto_decisions.schema.v1, PolicyRule:Decision_Policy.md§4"
owner_hints:
  - Plans/Project_Output_Artifacts.md
  - Plans/Decision_Policy.md
```

### POA-017 - Sharded-Only Plan Graph Root

```yaml
plan_unit_id: POA-017
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Puppet Master produces user-project plans as a canonical sharded-only graph under .puppet-master/project/plan_graph/, while plan.md remains the required human-readable view.
gui_related: true
gui_classification_reason: This unit preserves the user-visible human plan view boundary while defining the sharded headless graph root.
split_recommended: false
depends_on:
  - POA-013
  - POA-015
unblocks: []
acceptance_criteria:
  - "Sharded-Only Plan Graph Root remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "The sharded graph remains canonical headless input and plan.md remains the human-readable view."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: plan_graph_entrypoint_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0021
preserved_exact_tokens:
  - "sharded-only plan graph"
  - ".puppet-master/project/plan_graph/"
  - "canonical headless execution input"
  - "plan.md"
  - "pm.project-plan-graph-index.v1"
negative_constraints: []
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.project-plan-graph-index.v1, ContractName:Plans/Project_Output_Artifacts.md"
  - "ContractRef: SchemaID:pm.project-plan-graph-index.v1"
owner_hints:
  - Plans/Project_Output_Artifacts.md
```

### POA-018 - Locked Plan Graph Entrypoint And Noncanonical Monolithic Export

```yaml
plan_unit_id: POA-018
unit_type: decision
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  The canonical graph entrypoint is always plan_graph/index.json; node files live under nodes/, optional edges.json is allowed, and any monolithic graph is a labeled derived export only.
gui_related: false
gui_classification_reason: This unit defines canonical graph file authority and derived export disposition rather than visual presentation.
split_recommended: false
depends_on:
  - POA-017
unblocks: []
acceptance_criteria:
  - "Locked Plan Graph Entrypoint And Noncanonical Monolithic Export remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "No canonical .puppet-master/project/plan_graph.json is introduced."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: plan_graph_monolith_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: decision
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0022
preserved_exact_tokens:
  - ".puppet-master/project/plan_graph/index.json"
  - "nodes/<node_id>.json"
  - "edges.json"
  - "NO canonical .puppet-master/project/plan_graph.json"
  - "plan_graph/exports/plan_graph.monolithic.json"
  - "locked decision"
  - "no open questions remain"
negative_constraints:
  - "There is no canonical .puppet-master/project/plan_graph.json; monolithic export is never canonical input for orchestration or validation."
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.project-plan-graph-index.v1, ContractName:Plans/Project_Output_Artifacts.md"
stale_retired_dispositions:
  - "2026-02-24: Marked .puppet-master/project/plan_graph/exports/plan_graph.monolithic.json as an optional, non-canonical derived export."
owner_hints:
  - Plans/Project_Output_Artifacts.md
```

### POA-019 - Deterministic Node IDs

```yaml
plan_unit_id: POA-019
unit_type: constraint
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Node IDs must be stable and reproducible from canonical node intent for identical inputs so shard filenames remain deterministic.
gui_related: false
gui_classification_reason: This unit defines deterministic identity constraints rather than visual presentation.
split_recommended: false
depends_on:
  - POA-017
unblocks: []
acceptance_criteria:
  - "Deterministic Node IDs remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "Node IDs do not depend on nondeterministic inputs."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: node_id_nondeterminism
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: constraint
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0023
preserved_exact_tokens:
  - "stable and deterministic"
  - "timestamps"
  - "randomness"
  - "session IDs"
  - "canonical representation of the node intent"
  - "Invariant:INV-005"
  - "PolicyRule:Decision_Policy.md§2"
negative_constraints:
  - "Node IDs must not depend on timestamps, randomness, session IDs, or nondeterministic ordering."
preserved_contractrefs:
  - "ContractRef: Invariant:INV-005, PolicyRule:Decision_Policy.md§2"
owner_hints:
  - Plans/Project_Output_Artifacts.md
```

### POA-020 - Canonical Plan Graph Index Requirements

```yaml
plan_unit_id: POA-020
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  plan_graph/index.json is the required canonical graph entrypoint with schema version, node shard listing and hashes, entrypoints, deterministic execution ordering, validation targets, Executor Protocol status semantics, and canonical dependency semantics driven by blockers[].
gui_related: true
gui_classification_reason: The source span is GUI-related in the migration map because it preserves user-visible plan graph entrypoint and validation target semantics alongside headless execution rules.
split_recommended: false
depends_on:
  - POA-018
  - POA-019
unblocks: []
acceptance_criteria:
  - "Canonical Plan Graph Index Requirements remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "Index requirements preserve canonical dependency semantics and Executor Protocol status alignment."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: plan_graph_index_schema_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0024
preserved_exact_tokens:
  - "schema_version"
  - "nodes[]"
  - "nodes/<node_id>.json"
  - "sha256"
  - "entrypoints"
  - "execution_ordering"
  - "execution_ordering.node_state_source"
  - "validation.targets"
  - "acceptance_manifest"
  - "contracts_index"
  - "blockers[]"
  - "unblocks[]"
  - "depends_on[]"
  - "edges.json"
  - "Plans/Executor_Protocol.md"
negative_constraints:
  - "Graph execution must not rely on GUI-only artifacts."
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.project-plan-graph-index.v1, ContractName:Plans/Project_Output_Artifacts.md"
  - "ContractRef: SchemaID:pm.project-plan-graph-index.v1, ContractName:Plans/Executor_Protocol.md"
compatibility_only_notes:
  - "depends_on[] is optional compatibility metadata only, and edges.json is a derived consistency artifact rather than authority."
owner_hints:
  - Plans/Project_Output_Artifacts.md
  - Plans/Executor_Protocol.md
```

### POA-021 - Plan Graph Node Shard Required Fields

```yaml
plan_unit_id: POA-021
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Node shards under plan_graph/nodes/<node_id>.json must conform to pm.project-plan-node.v1, include all required lifecycle, policy, evidence, dependency, decision, and readiness fields, and keep filename node_id, ProjectContract:*, acceptance[], and evidence_required.path integrity aligned.
gui_related: false
gui_classification_reason: This unit defines sharded node schema and integrity behavior rather than visual presentation.
split_recommended: false
depends_on:
  - "POA-020"
unblocks: []
acceptance_criteria:
  - "Plan Graph Node Shard Required Fields remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: project_plan_node_schema_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0025
preserved_exact_tokens:
  - "node_id"
  - "objective"
  - "contract_refs"
  - "acceptance"
  - "evidence_required"
  - "allowed_tools"
  - "tool_policy_mode"
  - "policy_mode"
  - "change_budget"
  - "blockers"
  - "unblocks"
  - "status"
  - "evidence_pointer"
  - "verifier_result"
  - "decision_refs"
  - "spec_lock_requirements"
negative_constraints:
  - "No manual-only acceptance checks are allowed."
  - "evidence_required.path is reserved execution evidence, not initial Project Plan Package output."
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.project-plan-node.v1, ContractName:Plans/Project_Output_Artifacts.md"
  - "ContractRef: SchemaID:pm.project-plan-node.v1, Gate:GATE-001"
  - "ContractRef: SchemaID:pm.project-plan-node.v1, Gate:GATE-001, ContractName:Plans/Project_Output_Artifacts.md"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-022 - Optional Edges Consistency Artifact

```yaml
plan_unit_id: POA-022
unit_type: constraint
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  plan_graph/edges.json is optional and, if present, must be consistent with shard dependency semantics.
gui_related: false
gui_classification_reason: This unit defines optional dependency projection behavior rather than visual presentation.
split_recommended: false
depends_on:
  - "POA-021"
unblocks: []
acceptance_criteria:
  - "Optional Edges Consistency Artifact remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: optional_edges_authority_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: constraint
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0026
preserved_exact_tokens:
  - "edges.json"
  - "blockers"
  - "unblocks"
  - "depends_on"
negative_constraints:
  - "edges.json must not be required for headless execution and must not override shard-local blockers[]."
preserved_contractrefs:
  - "ContractRef: Gate:GATE-001, ContractName:Plans/Project_Output_Artifacts.md"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-023 - Noncanonical Monolithic Graph Export

```yaml
plan_unit_id: POA-023
unit_type: constraint
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  plan_graph/exports/plan_graph.monolithic.json may exist only as a faithful, lossless, noncanonical derived export.
gui_related: false
gui_classification_reason: This unit defines derived export disposition rather than visual presentation.
split_recommended: false
depends_on:
  - "POA-018"
  - "POA-021"
unblocks: []
acceptance_criteria:
  - "Noncanonical Monolithic Graph Export remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: noncanonical_export_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: constraint
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0027
preserved_exact_tokens:
  - "pm.project-plan-graph.v1"
  - "same node IDs"
  - "same node fields"
  - "same entrypoints"
negative_constraints:
  - "The monolithic graph is not canonical and must not be required for validation or orchestration."
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.project-plan-graph.v1, ContractName:Plans/Project_Output_Artifacts.md"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-024 - Seglog Artifact Event Persistence Fields

```yaml
plan_unit_id: POA-024
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Project Plan Package artifacts are canonical in seglog, with filesystem as regenerable export/cache and required artifact-event fields sufficient for hash-verified reconstruction.
gui_related: false
gui_classification_reason: This unit defines persistence event fields and reconstruction semantics rather than visual presentation.
split_recommended: false
depends_on:
  - "POA-007"
unblocks: []
acceptance_criteria:
  - "Seglog Artifact Event Persistence Fields remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
  - "After a cached Project Plan Package artifact is removed, replay for its logical_path rebuilds the file. The SHA256 digest of the resulting bytes equals the recorded content_hash for that path."
  - "A persisted Project Plan Package artifact payload supplies artifact_id, artifact_type, workspace-root-relative logical_path, content_bytes, content_hash, session_id and agent_id. It has no schema_version or ts of its own, and its EventRecord envelope supplies payload_schema_id, occurred_at_utc and persisted_at_utc."
  - "On the governed inline/reference route, a complete payload body over the inline limit is recovered through its payload reference. The reconstructed artifact bytes are binary, and an inline base64 encoding is inadmissible."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: seglog_artifact_event_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0028
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0029
preserved_exact_tokens:
  - "artifact_id"
  - "artifact_type"
  - "schema_version"
  - "logical_path"
  - "content_bytes"
  - "content_hash"
  - "ts"
  - "session_id"
  - "agent_id"
  - "workspace-root relative"
  - "SHA-256"
negative_constraints:
  - "`schema_version` and `ts` are preserved source tokens only, never artifact-event field names; the EventRecord envelope's writer version, `payload_schema_id`, `occurred_at_utc` and `persisted_at_utc` carry those meanings."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, Primitive:Seglog"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-025 - Canonical Project Plan Package Artifact Types

```yaml
plan_unit_id: POA-025
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  The canonical artifact_type registry maps Project Plan Package artifact types to their required, optional, GUI, validation, traceability, and quickstart logical paths.
gui_related: true
gui_classification_reason: The source span includes optional GUI artifact types and user-visible package artifact registry entries.
split_recommended: false
depends_on:
  - "POA-024"
unblocks: []
acceptance_criteria:
  - "Canonical Project Plan Package Artifact Types remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: artifact_type_registry_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0030
preserved_exact_tokens:
  - "requirements"
  - "contracts_pack"
  - "plan_human"
  - "plan_graph_index"
  - "plan_graph_node"
  - "plan_graph_edges"
  - "plan_graph_monolith"
  - "acceptance_manifest"
  - "auto_decisions"
  - "ui_wiring_matrix"
  - "ui_command_catalog"
  - "validation_pass_report"
  - "requirements_quality_report"
  - "requirements_coverage_json"
  - "requirements_coverage_md"
  - "quickstart_md"
negative_constraints:
  - "plan_graph_monolith remains optional and noncanonical."
preserved_contractrefs: []
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-026 - Validator Graph Integrity And Headless Execution

```yaml
plan_unit_id: POA-026
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Validators must prove sharded graph validity, shard hashes, contract references, acceptance coverage, seglog hash matching, headless orchestration, and optional monolithic export consistency.
gui_related: true
gui_classification_reason: The source span includes validation behavior that explicitly excludes reliance on GUI artifacts while preserving GUI-artifact boundary checks.
split_recommended: false
depends_on:
  - "POA-021"
  - "POA-025"
unblocks: []
acceptance_criteria:
  - "Validator Graph Integrity And Headless Execution remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
  - "On an otherwise valid package the shard-integrity check passes for matching shard bytes. Changing one shard without updating its nodes[].sha256 makes that check fail."
  - "After a filesystem export is rebuilt by replay, the validator checks the seglog content_hash against the materialized bytes for each logical_path and the index hashes against the materialized node shards."
  - "Headless ordering and policy enforcement can use the graph index and its referenced shards without plan.md, GUI artifacts or a monolithic export."
  - "Each node’s ProjectContract reference resolves through the contract index, and each acceptance check ID appears under that node in the acceptance manifest."
  - "When a monolithic export is present, it validates against its schema and its node IDs, node fields and entrypoints agree with the canonical shards."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: validator_graph_integrity_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0031
preserved_exact_tokens:
  - "plan_graph/index.json"
  - "nodes[].path"
  - "nodes[].sha256"
  - "ProjectContract:*"
  - "contracts/index.json"
  - "acceptance_manifest.json"
  - "content_hash"
  - "plan.md"
  - "GUI artifacts"
  - "plan_graph.monolithic.json"
negative_constraints:
  - "Headless orchestration must not depend on plan.md, GUI artifacts, or optional monolithic exports."
preserved_contractrefs:
  - "ContractRef: Gate:GATE-001, Gate:GATE-005, Gate:GATE-009, ContractName:Plans/Project_Output_Artifacts.md"
  - "ContractRef: Gate:GATE-001, Gate:GATE-005, Gate:GATE-009"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-027 - Validation Sweep Completeness And Post-Pass Finality

```yaml
plan_unit_id: POA-027
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Validation sweeps must produce Auditor cycle reports tied by workflow_run_id,
  preserve provider/model provenance, remain deterministic/headless, and
  validate post-loop corrected artifacts until certified or critically blocked;
  zero or more legacy pass-shaped report rows may exist only as import/export/search compatibility mirrors.
gui_related: true
gui_classification_reason: The source span is GUI-related in the migration map and covers user-visible validation sweep provenance and corrected output finality.
split_recommended: false
depends_on:
  - "POA-026"
unblocks: []
acceptance_criteria:
  - "Validation Sweep Completeness And Post-Pass Finality remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
  - "A validation sweep produces Auditor cycle reports tied by workflow_run_id."
  - "Corrected artifacts are validated until they are certified or the run is critically blocked."
  - "A legacy pass-shaped report row exists only as an import, export or search compatibility mirror."
  - "A sweep preserves provider and model provenance and stays deterministic and headless."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: validation_sweep_finality_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0031
preserved_exact_tokens:
  - "validation_pass_report"
  - "pass_number 1, 2, 3"
  - "workflow_run_id"
  - "changes_applied_summary"
  - "requirements.md"
  - "plan.md"
  - "quickstart.md"
  - "provider"
  - "model"
  - "model_roles.auditor.provider"
  - "model_roles.auditor.model"
negative_constraints:
  - "Certification-cycle summary contains no write-protected requirements.md or plan.md."
  - "No human approval gates occur inside the Auditor audit/repair/re-audit loop."
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.project-plan-graph-index.v1, ContractName:Plans/Project_Output_Artifacts.md"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-028 - Traceability And Quickstart Validator Integrity

```yaml
plan_unit_id: POA-028
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Validators must enforce requirements quality and coverage JSON integrity, Markdown/JSON ID parity, and optional quickstart command, count, and size constraints.
gui_related: true
gui_classification_reason: The source span is GUI-related in the migration map and includes human-readable traceability and quickstart validation outputs.
split_recommended: false
depends_on:
  - "POA-026"
unblocks: []
acceptance_criteria:
  - "Traceability And Quickstart Validator Integrity remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: traceability_quickstart_validation_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0031
preserved_exact_tokens:
  - "summary.total_requirements"
  - "uncovered_requirements[]"
  - "orphaned_node_requirement_refs[]"
  - "uncovered_acceptance[]"
  - "requirements_coverage.md"
  - "nodes[].checks[].commands[].cmd"
  - "<= 20"
  - "<= 16384 bytes"
negative_constraints:
  - "Orchestration, planning, and validator correctness must not depend on quickstart.md."
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.requirements_quality_report.schema.v1, SchemaID:pm.requirements_coverage.schema.v1, SchemaID:pm.acceptance_manifest.schema.v1, Gate:GATE-011, ContractName:Plans/Project_Output_Artifacts.md"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-029 - Auditor Cycle Report Lineage Bridge

```yaml
plan_unit_id: POA-029
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Auditor cycle reports remain upstream artifacts but must bridge backward to planning/wizard state and forward to launched execution through explicit lineage and runtime/account identity fields. The legacy `validation_pass_report` artifact family name is a compatibility mirror, not a fixed validation-pass model selector; plans-to-code audit, verification, certification, quality gates, and evidence review route to Auditor Model, and broad artifact-family rename remains deferred.
gui_related: true
gui_classification_reason: The source span is GUI-related in the migration map and preserves History/Ledger/export lineage for Auditor cycle reports and legacy compatibility mirrors.
split_recommended: false
depends_on:
  - "POA-027"
unblocks: []
acceptance_criteria:
  - "Auditor Cycle Report Lineage Bridge remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "validation_pass_report remains a compatibility mirror artifact-family lineage name with compatibility_only true and cycle_report_ref, not a user-facing validation-pass model selector."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: validation_pass_lineage_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0031
preserved_exact_tokens:
  - "project_id"
  - "wizard_id?"
  - "thread_id?"
  - "phase_plan_ref?"
  - "staged bundle refs"
  - "requirements_quality_report_ref?"
  - "promoted artifact refs"
  - "workflow_run_id"
  - "requested/effective runtime identity snapshot refs"
  - "effective_account_id?"
  - "execution_role"
  - "run_id?"
  - "pass_verdict"
  - "skipped"
negative_constraints:
  - "Auditor cycle reports and legacy validation_pass_report mirrors do not become runtime attempts."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/storage-plan.md, ContractName:Plans/Prompt_Pipeline.md, ContractName:Plans/Runtime_Artifacts_Panel.md"
  - "ContractRef: ContractName:Plans/Orchestrator_Page.md, ContractName:Plans/Decision_Policy.md, ContractName:Plans/Contracts_V0.md"
  - "ContractRef: Plans/Contracts_V0.md#3.3 Requirements quality events, Plans/assistant-chat-design.md#26. Auditor Audit-To-Repair Loop Model/Provider Settings (Invariant Sweep) And Loop Specification"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-030 - Traceability Outputs Classification

```yaml
plan_unit_id: POA-030
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Traceability outputs are derived, noncanonical for planning decisions, and canonical for verification outputs.
gui_related: false
gui_classification_reason: This unit defines traceability output authority and classification rather than visual presentation.
split_recommended: false
depends_on:
  - "POA-028"
unblocks: []
acceptance_criteria:
  - "Traceability Outputs Classification remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: traceability_classification_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0032
preserved_exact_tokens:
  - "derived"
  - "non-canonical"
  - "canonical"
  - "requirements quality"
  - "coverage reports"
negative_constraints: []
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.requirements_quality_report.schema.v1, SchemaID:pm.requirements_coverage.schema.v1, SchemaID:pm.project-plan-node.v1, SchemaID:pm.acceptance_manifest.schema.v1, Gate:GATE-011"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-031 - Requirements Quality Report Artifact

```yaml
plan_unit_id: POA-031
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  requirements_quality_report.json is the machine-readable requirements quality artifact, validates against pm.requirements_quality_report.schema.v1, and is verification-canonical but noncanonical for planning decisions.
gui_related: false
gui_classification_reason: This unit defines a derived verification artifact path and schema rather than visual presentation.
split_recommended: false
depends_on:
  - "POA-030"
unblocks: []
acceptance_criteria:
  - "Requirements Quality Report Artifact remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: requirements_quality_report_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0033
preserved_exact_tokens:
  - ".puppet-master/project/traceability/requirements_quality_report.json"
  - "pm.requirements_quality_report.schema.v1"
  - "verification-canonical"
  - "non-canonical for planning decisions"
negative_constraints: []
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.requirements_quality_report.schema.v1"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-032 - Requirements Coverage JSON And Requirement Extraction

```yaml
plan_unit_id: POA-032
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  requirements_coverage.json validates against pm.requirements_coverage.schema.v1 and is generated by extracting authoritative requirement IDs from requirements.md into requirements[] with initial uncovered coverage state.
gui_related: false
gui_classification_reason: This unit defines machine-readable traceability extraction rules rather than visual presentation.
split_recommended: false
depends_on:
  - "POA-030"
unblocks: []
acceptance_criteria:
  - "Requirements Coverage JSON And Requirement Extraction remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: requirements_coverage_extraction_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0034
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0035
preserved_exact_tokens:
  - ".puppet-master/project/traceability/requirements_coverage.json"
  - "pm.requirements_coverage.schema.v1"
  - "FR-[0-9]{3,}"
  - "NFR-[0-9]{3,}"
  - "REQ-[0-9]{3,}"
  - "requirements[]"
  - "node_ids: []"
  - "acceptance_check_ids: []"
  - "coverage_status: \"uncovered\""
negative_constraints: []
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.requirements_coverage.schema.v1"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-033 - Node Requirement Refs Coverage Mapping

```yaml
plan_unit_id: POA-033
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Node shard requirement_refs map known requirement IDs to node_ids[] and record unknown refs in orphaned_node_requirement_refs[] with the req_id_not_in_requirements_md sentinel.
gui_related: false
gui_classification_reason: This unit defines coverage mapping logic rather than visual presentation.
split_recommended: false
depends_on:
  - "POA-032"
unblocks: []
acceptance_criteria:
  - "Node Requirement Refs Coverage Mapping remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: node_requirement_ref_mapping_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0036
preserved_exact_tokens:
  - "requirement_refs: string[]"
  - "orphaned_node_requirement_refs[]"
  - "req_id_not_in_requirements_md"
negative_constraints: []
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.project-plan-node.v1"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-034 - Acceptance Manifest Requirement Mapping

```yaml
plan_unit_id: POA-034
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Acceptance manifest req_id fields map acceptance check IDs to known requirements while checks without req_id do not contribute and unknown req_id checks are ignored for uncovered_acceptance[] computation.
gui_related: false
gui_classification_reason: This unit defines acceptance coverage mapping semantics rather than visual presentation.
split_recommended: false
depends_on:
  - "POA-032"
unblocks: []
acceptance_criteria:
  - "Acceptance Manifest Requirement Mapping remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: acceptance_requirement_mapping_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0037
preserved_exact_tokens:
  - ".puppet-master/project/acceptance_manifest.json"
  - "req_id"
  - "check_id"
  - "acceptance_check_ids[]"
  - "uncovered_acceptance[]"
negative_constraints:
  - "Checks with no req_id do not contribute to coverage."
  - "Acceptance checks with unknown req_id are ignored for uncovered_acceptance[] computation."
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.acceptance_manifest.schema.v1, Gate:GATE-011, ContractName:Plans/Project_Output_Artifacts.md"
  - "ContractRef: SchemaID:pm.acceptance_manifest.schema.v1, ContractName:Plans/Project_Output_Artifacts.md"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-035 - Coverage Status And Uncovered Acceptance Rules

```yaml
plan_unit_id: POA-035
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Coverage status is computed as covered, partially_covered, or uncovered from node and acceptance mappings, and uncovered_acceptance[] records only requirements with node coverage but no mapped acceptance checks.
gui_related: false
gui_classification_reason: This unit defines coverage computation semantics rather than visual presentation.
split_recommended: false
depends_on:
  - "POA-033"
  - "POA-034"
unblocks: []
acceptance_criteria:
  - "Coverage Status And Uncovered Acceptance Rules remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: coverage_status_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0038
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0039
preserved_exact_tokens:
  - "\"covered\""
  - "\"partially_covered\""
  - "\"uncovered\""
  - "no_acceptance_check_maps_to_this_requirement"
negative_constraints: []
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.requirements_coverage.schema.v1, ContractName:Plans/Project_Output_Artifacts.md"
  - "ContractRef: SchemaID:pm.requirements_coverage.schema.v1, ContractName:Plans/requirements_coverage.schema.json"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-036 - Requirements Coverage Summary Computation

```yaml
plan_unit_id: POA-036
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  The requirements_coverage summary object is computed after all mapping steps and reports total, covered, partially covered, uncovered, orphaned_refs, and uncovered_acceptance_count values from the generated collections.
gui_related: false
gui_classification_reason: This unit defines summary computation rather than visual presentation.
split_recommended: false
depends_on:
  - "POA-035"
unblocks: []
acceptance_criteria:
  - "Requirements Coverage Summary Computation remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: coverage_summary_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0040
preserved_exact_tokens:
  - "total_requirements"
  - "covered"
  - "partially_covered"
  - "uncovered"
  - "orphaned_refs"
  - "uncovered_acceptance_count"
negative_constraints: []
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.requirements_coverage.schema.v1, ContractName:Plans/Project_Output_Artifacts.md"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-037 - Human-Readable Requirements Coverage Markdown

```yaml
plan_unit_id: POA-037
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  requirements_coverage.md is regenerated deterministically from requirements_coverage.json and must match JSON counts and IDs exactly while listing covered, partially covered, uncovered, orphaned, and uncovered acceptance entries.
gui_related: false
gui_classification_reason: This unit defines human-readable verification output generation but not GUI layout or styling.
split_recommended: false
depends_on:
  - "POA-036"
unblocks: []
acceptance_criteria:
  - "Human-Readable Requirements Coverage Markdown remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: requirements_coverage_markdown_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0041
preserved_exact_tokens:
  - "requirements_coverage.md"
  - "regenerated deterministically"
  - "exact counts and IDs"
  - "covered"
  - "partially covered"
  - "uncovered"
  - "orphaned node requirement_refs"
  - "uncovered acceptance requirements"
negative_constraints: []
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.requirements_coverage.schema.v1, ContractName:Plans/Project_Output_Artifacts.md"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-038 - Traceability Verifier Integrity Checks

```yaml
plan_unit_id: POA-038
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  The verifier must enforce deterministic traceability integrity checks including summary count equality, uncovered and orphaned lengths, Markdown ID parity, and JSON schema validation.
gui_related: false
gui_classification_reason: This unit defines verifier checks rather than visual presentation.
split_recommended: false
depends_on:
  - "POA-031"
  - "POA-037"
unblocks: []
acceptance_criteria:
  - "Traceability Verifier Integrity Checks remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: traceability_verifier_integrity_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0042
preserved_exact_tokens:
  - "summary.total_requirements"
  - "len(requirements[])"
  - "len(uncovered_requirements[])"
  - "len(orphaned_node_requirement_refs[])"
  - "len(uncovered_acceptance[])"
  - "requirements_coverage.md"
  - "Plans/requirements_coverage.schema.json"
  - "Plans/requirements_quality_report.schema.json"
negative_constraints: []
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.requirements_quality_report.schema.v1, SchemaID:pm.requirements_coverage.schema.v1, ContractName:Plans/Project_Output_Artifacts.md"
  - "ContractRef: SchemaID:pm.requirements_coverage.schema.v1"
  - "ContractRef: SchemaID:pm.requirements_coverage.schema.v1, Gate:GATE-011"
  - "ContractRef: SchemaID:pm.requirements_quality_report.schema.v1"
  - "ContractRef: SchemaID:pm.requirements_quality_report.schema.v1, SchemaID:pm.requirements_coverage.schema.v1, SchemaID:pm.project-plan-node.v1, SchemaID:pm.acceptance_manifest.schema.v1, Gate:GATE-011"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-039 - Traceability Outputs Seglog Persistence

```yaml
plan_unit_id: POA-039
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Traceability outputs persist to seglog as requirements_quality_report, requirements_coverage_json, and requirements_coverage_md artifact types, with filesystem files regenerable from seglog.
gui_related: false
gui_classification_reason: This unit defines persistence for traceability outputs rather than visual presentation.
split_recommended: false
depends_on:
  - "POA-024"
  - "POA-038"
unblocks: []
acceptance_criteria:
  - "Traceability Outputs Seglog Persistence remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
  - "A traceability output persists to seglog under the artifact type requirements_quality_report, requirements_coverage_json or requirements_coverage_md."
  - "A filesystem copy of a traceability output is regenerable from seglog."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: traceability_seglog_persistence_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0043
preserved_exact_tokens:
  - "requirements_quality_report"
  - "requirements_coverage_json"
  - "requirements_coverage_md"
  - "Contracts_V0.md#EventRecord"
  - "Primitive:Seglog"
negative_constraints: []
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/Contracts_V0.md#EventRecord, Primitive:Seglog"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-040 - Optional Quickstart Derived Convenience Contract

```yaml
plan_unit_id: POA-040
unit_type: constraint
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  quickstart.md is an optional derived convenience output and is noncanonical for planning and orchestration.
gui_related: false
gui_classification_reason: This unit defines human convenience output authority rather than visual presentation.
split_recommended: false
depends_on:
  - "POA-028"
unblocks: []
acceptance_criteria:
  - "Optional Quickstart Derived Convenience Contract remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: quickstart_authority_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: constraint
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0044
preserved_exact_tokens:
  - ".puppet-master/project/quickstart.md"
  - "derived convenience output"
  - "non-canonical for planning and orchestration"
negative_constraints:
  - "AI correctness, planning correctness, and validator correctness must not depend on quickstart.md."
preserved_contractrefs:
  - "ContractRef: ContractName:Plans/Project_Output_Artifacts.md, SchemaID:pm.acceptance_manifest.schema.v1"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-041 - Quickstart Deterministic Generation Rules

```yaml
plan_unit_id: POA-041
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  quickstart.md is generated deterministically from acceptance_manifest commands using manifest traversal order, fixed count and byte limits, verbatim command membership, and the exact truncation note.
gui_related: false
gui_classification_reason: This unit defines deterministic file generation rules rather than visual presentation.
split_recommended: false
depends_on:
  - "POA-040"
unblocks: []
acceptance_criteria:
  - "Quickstart Deterministic Generation Rules remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: quickstart_generation_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0045
preserved_exact_tokens:
  - "nodes[].checks[].commands[].cmd"
  - "no synthesis, normalization, aliasing, interpolation, or reformatting"
  - "manifest traversal order"
  - "max_commands = 20"
  - "max_file_size_bytes = 16384"
  - "... truncated; see .puppet-master/project/acceptance_manifest.json for complete checks"
negative_constraints: []
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.acceptance_manifest.schema.v1, ContractName:Plans/Project_Output_Artifacts.md"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-042 - Quickstart Validation Rules

```yaml
plan_unit_id: POA-042
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  If quickstart.md is present, validators enforce file size, executable command count, verbatim command membership in acceptance_manifest, and absence of commands not present in the manifest command set.
gui_related: false
gui_classification_reason: This unit defines validation rules for a derived convenience file rather than visual presentation.
split_recommended: false
depends_on:
  - "POA-041"
unblocks: []
acceptance_criteria:
  - "Quickstart Validation Rules remains addressable as a fine-grained Project Output Artifacts PlanUnit."
  - "ContractRefs, anchors, exact tokens, negative constraints, compatibility-only notes, stale/retired dispositions, owner/consumer boundaries, and source lineage from the source spans remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: quickstart_validation_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0046
preserved_exact_tokens:
  - "<= 16384 bytes"
  - "<= 20"
  - "nodes[].checks[].commands[].cmd"
  - "no command appears that is absent from the manifest command set"
negative_constraints: []
preserved_contractrefs:
  - "ContractRef: SchemaID:pm.acceptance_manifest.schema.v1, ContractName:Plans/Project_Output_Artifacts.md"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-043 - Change Summary Source-Lineage Map

```yaml
plan_unit_id: POA-043
unit_type: source_lineage_disposition
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  The change summary is source-lineage coverage only: it records historical additions for document packaging, traceability outputs, validation sweep hardening, validation_pass_report typing, sharded-only plan graph, noncanonical monolithic export, Project Plan Package SSOT replacement, seglog persistence, DRY contract references, and schema terminology alignment without overriding implementation-facing PlanUnits.
gui_related: false
gui_classification_reason: This unit preserves source lineage, runtime evidence, or validation artifact lineage rather than GUI implementation or visual presentation.
split_recommended: false
depends_on:
  - "POA-011"
  - "POA-018"
  - "POA-024"
  - "POA-032"
  - "POA-038"
  - "POA-042"
unblocks: []
acceptance_criteria:
  - "Change Summary Source-Lineage Map remains addressable as a fine-grained Project Output Artifacts PlanUnit or disposition."
  - "ContractRefs, anchors, exact tokens, negative constraints, owner/consumer boundaries, and source lineage remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: source_lineage_changelog_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: source_lineage_disposition
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0047
preserved_exact_tokens:
  - ".docset/"
  - "pointer stub"
  - "requirements_quality_report.json"
  - "pm.requirements_quality_report.schema.v1"
  - "orphaned_node_requirement_refs[].reason"
  - "uncovered_acceptance[]"
  - "single Auditor validation loop"
  - "model_roles.auditor.*"
  - "unresolved_findings[]"
  - "validation_pass_report"
  - "sharded-only"
  - ".puppet-master/project/plan_graph/index.json"
  - "plan_graph/exports/plan_graph.monolithic.json"
  - "optional, non-canonical"
  - ".puppet-master/project/**"
  - "seglog"
  - "ProjectContract:*"
negative_constraints:
  - "This changelog/source-lineage coverage must not override implementation-facing POA-002 through POA-042."
preserved_contractrefs:
  - "Cross-ref: Plans/Document_Packaging_Policy.md §7"
  - "ContractRefs: SchemaID:pm.requirements_coverage.schema.v1, SchemaID:pm.project-plan-node.v1, SchemaID:pm.acceptance_manifest.schema.v1, Gate:GATE-011"
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-044 - Runtime Evidence Projection Consumer Boundary

```yaml
plan_unit_id: POA-044
unit_type: constraint
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Runtime evidence projections remain downstream consumers of the storage-owned receipt packet.
gui_related: false
gui_classification_reason: This unit preserves source lineage, runtime evidence, or validation artifact lineage rather than GUI implementation or visual presentation.
split_recommended: false
depends_on:
  - "POA-006"
  - "POA-024"
unblocks: []
acceptance_criteria:
  - "Runtime Evidence Projection Consumer Boundary remains addressable as a fine-grained Project Output Artifacts PlanUnit or disposition."
  - "ContractRefs, anchors, exact tokens, negative constraints, owner/consumer boundaries, and source lineage remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: runtime_evidence_projection_boundary_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: constraint
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0048
preserved_exact_tokens:
  - "Runtime Evidence and Degradation Artifact Addendum (2026-03-08)"
  - "Runtime evidence projections"
  - "downstream consumers"
  - "storage-owned receipt packet"
negative_constraints: []
preserved_contractrefs: []
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
  - "Plans/storage-plan.md"
```

### POA-045 - Validation Artifact Lineage Required Fields

```yaml
plan_unit_id: POA-045
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Validation artifact lineage requires auditor_cycle_report, workflow_run_id, pass_verdict, phase_plan_ref, requirements_quality_report_ref, and any legacy validation_pass_report mirror to carry compatibility_only true plus cycle_report_ref; validation lineage stays concrete and inspectable, and report records remain upstream artifacts rather than local replacement identifiers.
gui_related: false
gui_classification_reason: This unit preserves source lineage, runtime evidence, or validation artifact lineage rather than GUI implementation or visual presentation.
split_recommended: false
depends_on:
  - "POA-029"
  - "POA-031"
  - "POA-038"
unblocks: []
acceptance_criteria:
  - "Validation Artifact Lineage Required Fields remains addressable as a fine-grained Project Output Artifacts PlanUnit or disposition."
  - "ContractRefs, anchors, exact tokens, negative constraints, owner/consumer boundaries, and source lineage remain preserved."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this PlanUnit."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: validation_artifact_lineage_drift
reasoning_tier: standard
context_scope: project_output_artifacts
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: requirement
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0049
preserved_exact_tokens:
  - "validation_pass_report"
  - "workflow_run_id"
  - "pass_verdict"
  - "phase_plan_ref"
  - "requirements_quality_report_ref"
  - "Validation lineage stays concrete and inspectable."
  - "Pass reports remain upstream artifacts rather than local replacement identifiers."
negative_constraints: []
preserved_contractrefs: []
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

### POA-001 - Project Output Artifacts Retired Source-Preserving Bridge

```yaml
plan_unit_id: POA-001
unit_type: compatibility_disposition
status: retired
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  POA-001 is retired to migration-lineage-only compatibility disposition after Phase 2B batch 152. Project_Output_Artifacts-S0001 through Project_Output_Artifacts-S0046 are covered by POA-002 through POA-042, Project_Output_Artifacts-S0047 through Project_Output_Artifacts-S0049 are covered by POA-043 through POA-045, S0050/S0051/S0053 are generated structural/audit dispositions, and S0052 is retired bridge lineage. POA-001 must not re-own or override implementation-facing PlanUnits and must not use source_preserving_planunit compile mode.
gui_related: false
gui_classification_reason: The live retired bridge is migration/audit metadata only; historical GUI-related bridge tokens remain preserved by span_map and coverage_map.
split_recommended: false
depends_on:
  - "POA-002"
  - "POA-003"
  - "POA-004"
  - "POA-005"
  - "POA-006"
  - "POA-007"
  - "POA-008"
  - "POA-009"
  - "POA-010"
  - "POA-011"
  - "POA-012"
  - "POA-013"
  - "POA-014"
  - "POA-015"
  - "POA-016"
  - "POA-017"
  - "POA-018"
  - "POA-019"
  - "POA-020"
  - "POA-021"
  - "POA-022"
  - "POA-023"
  - "POA-024"
  - "POA-025"
  - "POA-026"
  - "POA-027"
  - "POA-028"
  - "POA-029"
  - "POA-030"
  - "POA-031"
  - "POA-032"
  - "POA-033"
  - "POA-034"
  - "POA-035"
  - "POA-036"
  - "POA-037"
  - "POA-038"
  - "POA-039"
  - "POA-040"
  - "POA-041"
  - "POA-042"
  - "POA-043"
  - "POA-044"
  - "POA-045"
unblocks: []
acceptance_criteria:
  - "POA-001 does not override POA-002 through POA-045 for Project_Output_Artifacts-S0001 through Project_Output_Artifacts-S0049."
  - "Generated Owner / Consumer Map, PlanUnits heading, retired bridge, and Migration Coverage spans remain available for exact-text audit."
  - "Plans/Project_Output_Artifacts.md has no residual source_preserving_planunit product coverage after this bridge retirement."
  - "No WorkNodes, NodeSeeds, executable queues, final node manifests, or production build tasks are created by this disposition."
validation_surfaces:
  - "python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: residual_bridge_overreach
reasoning_tier: standard
context_scope: project_output_artifacts_residual_bridge
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
node_compile_hint:
  mode: retired_source_preserving_bridge
  create_worknodes: false
source_lineage:
  - Plans/.plan_migration/pds-20260611-002-atomize-planunits/span_map.jsonl:Project_Output_Artifacts-S0052
preserved_exact_tokens:
  - "POA-001"
  - "Project Output Artifacts Residual Source-Preserving Bridge"
  - "Project Output Artifacts Retired Source-Preserving Bridge"
  - "source_preserving_planunit"
  - "retired_source_preserving_bridge"
  - "source_preserving_bridge_retired"
  - "Owner / Consumer Map"
  - "PlanUnits"
  - "Migration Coverage"
  - "POA-002"
  - "POA-045"
  - "Project_Output_Artifacts-S0052"
negative_constraints:
  - "POA-001 must not be used as implementation-ready product coverage for spans now mapped to POA-002 through POA-045."
  - "Do not remap Project_Output_Artifacts-S0001 through Project_Output_Artifacts-S0049 product coverage back to POA-001."
  - "POA-001 must not re-enter source_preserving_planunit mode after phase2b-152."
owner_hints:
  - "Plans/Project_Output_Artifacts.md"
```

## Migration Coverage

Original hash: `873ad4ab0fac4327e921959abc15ad6271f04bd544a04c7ca7ff4dc01ef5ac80`.

Run-scoped proof artifacts:
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/original_hashes.json`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/coverage_map.jsonl`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/anchor_aliases.json`

Original spans from `Project_Output_Artifacts-S0001` through `Project_Output_Artifacts-S0046` are preserved in place and atomized into fine-grained PlanUnits `POA-002` through `POA-042`; `Project_Output_Artifacts-S0047` through `Project_Output_Artifacts-S0049` are covered by `POA-043` through `POA-045`. Generated structural/audit spans `Project_Output_Artifacts-S0050` through `Project_Output_Artifacts-S0053` are explicitly dispositioned; `POA-001` is retired as bridge lineage and no residual `source_preserving_planunit` product coverage remains for `Plans/Project_Output_Artifacts.md`. This batch did not update Spec Lock, generated shards, evidence bundles, auto_decisions, or plan_graph, and it did not create WorkNodes, NodeSeeds, or executable build tasks.

## Ledger Compile Addendum - pldg-20260614-002

### POA-046 - Project Artifact Open By Identity Consumer Boundary

```yaml
plan_unit_id: POA-046
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Project output artifact opens consume the shared artifact identity/index contract without re-owning
  runtime artifact indexing. The storage-owned runtime artifact row key family remains
  `artifacts_index.v1:{project_id}:{artifact_id}`; project output artifacts may reference resolved
  artifact identity but must not redefine that index or collapse it to a project-only key. A project
  artifact open request must carry artifact identity, project owner/output family, storage ref,
  trust/freshness state, permissions/visibility boundary, lifecycle/integrity context, and desired
  open mode; FileManager handles file-backed realization only after the artifact identity boundary
  resolves whether the target is a workspace file, generated object, record-backed preview, or
  owner-surface route.
gui_related: true
gui_classification_reason: Opening project artifacts and routing to FileManager or preview surfaces is user-visible artifact behavior.
depends_on: [RAP-026]
unblocks: []
acceptance_criteria:
  - Project output artifacts do not redefine `artifacts_index.v1:{project_id}:{artifact_id}` or the older `artifacts_index:v1:{project_id}` source shorthand.
  - FileManager open actions receive resolved target type and trust/freshness state, not only a path-like string.
  - Runtime artifact identity and project output ownership remain distinct.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260614-002-part-3-fable-cleanup
risk_class: project_artifact_open_boundary_drift
reasoning_tier: standard
context_scope: project_artifact_open_by_identity
implementation_surfaces: [Plans/Project_Output_Artifacts.md, Plans/Runtime_Artifacts_Panel.md, Plans/FileManager.md]
node_compile_hint: {mode: project_artifact_identity_consumer, create_worknodes: false}
source_lineage:
  - pldg-20260614-002-part-3-fable-cleanup:atom-0040
  - pldg-20260614-002-part-3-fable-cleanup:atom-0051
  - pldg-20260614-002-part-3-fable-cleanup:atom-0097
  - pldg-20260614-002-part-3-fable-cleanup:atom-0098
preserved_exact_tokens: ["Project_Output_Artifacts.md:50", "artifacts_index.v1:{project_id}:{artifact_id}", "artifacts_index:v1:{project_id}", "open-by-artifact-identity", "FileManager", "artifact identity", "permissions/visibility boundary", "lifecycle status", "integrity/version data", "FileManager open-by-artifact-identity resolution semantics"]
compatibility_only_notes:
  - "`artifacts_index:v1:{project_id}` is source-lineage shorthand only; the storage-owned row key family remains `artifacts_index.v1:{project_id}:{artifact_id}`."
negative_constraints:
  - Do not collapse runtime artifact identity into project output ownership.
  - Do not pass unresolved artifact identity to FileManager as if it were a workspace path.
  - Do not drop artifact_id row identity or re-own runtime artifact indexing from Project_Output_Artifacts.
owner_hints: [Plans/Project_Output_Artifacts.md, Plans/Runtime_Artifacts_Panel.md, Plans/FileManager.md]
```

## Ledger Compile Addendum - pldg-20260617-001-plans-to-code-handoff

### POA-047 - Plans-To-Code Receipt Artifact Families

```yaml
plan_unit_id: POA-047
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
  Project_Output_Artifacts owns packaged output references for plans-to-code receipt families: PlanCompile receipt, ExecutorIntakeReport, worknode_dispatch_receipt, source_control_receipt, source_control_preflight_receipt, safe_point_receipt, worknode_change_receipt, test_run_receipt, auditor_cycle_report, auditor_verification_receipt, repair_attempt_receipt, legacy validation_pass_report compatibility mirrors, merge_or_promotion_receipt, worknode_completion_receipt, source-control finalization receipt, and model resolution receipt. Artifact records preserve source artifact, destination artifact, owner, validator, receipt, schema payload, retry route, rollback route, user escalation condition, evidence refs, changed artifacts, test artifacts, source-control refs, model receipts, and Auditor cycle refs without becoming the runtime source of truth.
  Receipt artifact families preserve canonical evidence as a separate truth layer and include source_artifact, destination_artifact, retry_route, rollback_route, and source-control context refs for handoff rows. Source-control receipt packaging preserves repo/worktree/branch/baseline/head/safe-point/changed-files/conflicts/rollback context through preflight, safe point, change, promotion, and finalization.
gui_related: false
gui_classification_reason: Receipt artifact packaging and references are evidence/artifact contracts, not visual presentation.
depends_on: [POA-046, EP-103, PNC-014]
unblocks: [POA-048, RAP-029, CV-289]
acceptance_criteria:
  - Receipt artifact families are named and discoverable in project output packages.
  - Artifacts preserve handoff, evidence, test, source-control, and model refs.
  - Legacy validation_pass_report rows are compatibility mirrors of auditor_cycle_report, carry compatibility_only true and cycle_report_ref, and are not active fixed Pass 1 / Pass 2 / Pass 3 process stages.
  - Project output artifacts package receipt references without replacing runtime, storage, or contract authority.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
risk_class: missing_completion_evidence
reasoning_tier: high
context_scope: plans_to_code_receipt_artifacts
implementation_surfaces: [Plans/Project_Output_Artifacts.md, Plans/Runtime_Artifacts_Panel.md, Plans/Contracts_V0.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: plans_to_code_receipt_artifacts, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0039
  - pldg-20260617-001-plans-to-code-handoff:atom-0040
  - pldg-20260617-001-plans-to-code-handoff:atom-0041
  - pldg-20260617-001-plans-to-code-handoff:atom-0055
  - pldg-20260617-001-plans-to-code-handoff:dec-0016
  - pldg-20260617-001-plans-to-code-handoff:dec-0017
preserved_exact_tokens:
  - "source_control_preflight_receipt"
  - "source_control_receipt"
  - "safe_point_receipt"
  - "worknode_change_receipt"
  - "merge_or_promotion_receipt"
  - "worknode_dispatch_receipt"
  - "test_run_receipt"
  - "auditor_cycle_report"
  - "auditor_verification_receipt"
  - "repair_attempt_receipt"
  - "worknode_completion_receipt"
  - "validation_pass_report"
  - "source evidence"
  - "canonical evidence"
  - "process evidence"
  - "governance evidence"
  - "test evidence"
  - "source-control evidence"
  - "branch/head state"
  - "changed-files"
  - "conflicts"
  - "rollback"
negative_constraints:
  - Do not make project output artifacts the runtime source of truth for receipt state.
owner_hints:
  - Plans/Project_Output_Artifacts.md
  - Plans/Runtime_Artifacts_Panel.md
  - Plans/Executor_Protocol.md
```

### POA-048 - GoalCompletionReceipt Artifact Contract

```yaml
plan_unit_id: POA-048
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: >-
    GoalCompletionReceipt final-certifier and Goal-type completion obligations are retired by DL-478.
    Output packages retain references to owner-produced WorkNode receipts, changed artifacts, validator outcomes, authority checks, evidence refs, unresolved risks, source-control receipts, test receipts, and model resolution receipts without certifying Goal completion. Source evidence, canonical evidence, process evidence, governance evidence, test evidence, source-control evidence, and final source-control context remain separate evidence layers.
gui_related: false
gui_classification_reason: Completion receipt package fields are evidence contracts, not visual presentation.
depends_on: [POA-047, EP-103]
unblocks: [RAP-029, CV-289]
acceptance_criteria:
  - Output packages impose no GoalCompletionReceipt certification or Goal-type completion gate.
  - Worker prose cannot substitute for missing receipts, test dispositions, source-control validity, or Auditor pass.
  - Completion receipt references preserve separate evidence truth layers.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-plans-verify.py validate-plans-to-code-handoff-schema
risk_class: false_completion
reasoning_tier: high
context_scope: goal_completion_artifact
implementation_surfaces: [Plans/Project_Output_Artifacts.md, Plans/Goal_Runtime_System.md, Plans/Executor_Protocol.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: goal_completion_receipt_artifact, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0043
  - pldg-20260617-001-plans-to-code-handoff:atom-0055
  - pldg-20260617-001-plans-to-code-handoff:dec-0018
  - pldg-20260617-001-plans-to-code-handoff:dec-0023
preserved_exact_tokens:
  - "GoalCompletionReceipt"
  - "canonical evidence"
  - "source-control context"
negative_constraints:
  - Do not accept worker says done as code completion.
owner_hints:
  - Plans/Project_Output_Artifacts.md
  - Plans/Goal_Runtime_System.md
  - Plans/Executor_Protocol.md
```

ContractRef: ContractName:Plans/Project_Output_Artifacts.md, ContractName:Plans/Executor_Protocol.md, ContractName:Plans/Goal_Runtime_System.md, ContractName:Plans/Runtime_Artifacts_Panel.md


## Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260618-001-prd-planning-wizard` into this existing owner or consumer doc. It does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### POA-049 - Planning Packs, Source Manifests, And Testing Evidence Artifacts

```yaml
plan_unit_id: POA-049
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: 'Approval creates an immutable, versioned Approved PRD Pack containing the primary PRD, accepted PRD-ledger snapshot, source manifest, traceability, assumptions and constraints, open questions, quality report, approval receipt, hashes, and version identity. PRD Builder preserves original uploaded artifacts byte-for-byte with stable source IDs, hashes, MIME/type metadata, and extraction status before semantic processing. Create deterministic text, heading, page, table, image, and offset projections plus a source manifest recording coverage, extraction warnings, skipped content, and parser versions. Planning topics may accept uploaded reference images and generate wireframes, architecture diagrams, data-flow diagrams, state diagrams, or visual references through the existing image system, with artifact IDs, provenance, topic links, version, and status. Online capability research records source URL or provider reference,
  publication or update time when available, retrieval time, tool and version, supported platform, license, cost, credential needs, installation scope, freshness, confidence, and selection rationale. Discovery, research, selection, installation, harness probe, visible session, user interaction, test result, artifact, exception, and cleanup operations produce typed receipts linked to project, PlanCompileRun, WorkNode, attempt, capability, and source currentness. Approve And Build creates a versioned immutable ApprovedPlanPack containing canonical Plan docs, PlanUnit and acceptance-unit snapshots and hashes, source PRD Pack, project-context snapshot, amendments, policies, testing requirements, audit evidence, closure records, readiness report, and planning-ledger lineage references.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "Approval creates an immutable, versioned Approved PRD Pack with the primary PRD, the accepted ledger snapshot, the source manifest, traceability, assumptions and constraints, open questions, the quality report, an approval receipt, hashes and version identity."
- "PRD Builder preserves an original uploaded artifact byte-for-byte, with its stable source ID, hash, MIME/type metadata and extraction status, before semantic processing, and the source manifest records coverage, extraction warnings, skipped content and parser versions."
- "Approve And Build creates a versioned immutable ApprovedPlanPack with the canonical Plan docs, the PlanUnit and acceptance-unit snapshots and hashes, the source PRD Pack, the project-context snapshot, amendments, policies, testing requirements, audit evidence, closure records, the readiness report and planning-ledger lineage references."
- "Online capability research records the source URL or provider reference, the publication or update time when available, the retrieval time, the tool and version, the supported platform, the license, the cost, credential needs, installation scope, freshness, confidence and the selection rationale."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: owner_drift
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Project_Output_Artifacts.md
- Plans/PRD_Builder.md
- Plans/Contracts_V0.md
- Plans/FileSafe.md
- Plans/Planning_Wizard.md
- Plans/Media_Generation_and_Capabilities.md
- Plans/Automated_Testing_System.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0027
- pldg-20260618-001-prd-planning-wizard:atom-0030
- pldg-20260618-001-prd-planning-wizard:atom-0031
- pldg-20260618-001-prd-planning-wizard:atom-0065
- pldg-20260618-001-prd-planning-wizard:atom-0085
- pldg-20260618-001-prd-planning-wizard:atom-0098
- pldg-20260618-001-prd-planning-wizard:atom-0102
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/02-prd-builder.md#SRC-PRD
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/03-planning-wizard.md#SRC-PLANNING
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/05-testing-and-visible-verification.md#SRC-TESTING
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/06-approve-build-plan-compile-worknodes.md#SRC-COMPILE
source_atom_ids:
- atom-0027
- atom-0030
- atom-0031
- atom-0065
- atom-0085
- atom-0098
- atom-0102
decision_refs:
- dec-0002
- dec-0009
- dec-0017
- dec-0021
correction_refs: []
preserved_exact_tokens:
- Approved PRD Pack
- immutable
- versioned
- byte-for-byte
- source IDs
- hashes
- source manifest
- deterministic projection
- parser version
- uploaded reference image
- generated reference image
- research provenance
- retrieval time
- selection rationale
- test capability receipt
- visible session receipt
- ApprovedPlanPack
negative_constraints: []
owner_hints:
- Plans/PRD_Builder.md
- Plans/Contracts_V0.md
- Plans/Project_Output_Artifacts.md
- Plans/FileSafe.md
- Plans/Planning_Wizard.md
- Plans/Media_Generation_and_Capabilities.md
- Plans/Automated_Testing_System.md
```


## Ledger Compile Addendum - pldg-20260626-001-feature-name

This addendum compiles accepted source-lineage obligations from bootstrap ledger `pldg-20260626-001-feature-name` into this existing owner/consumer doc. It creates canonical PlanUnits only; it does not create WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, generated governance artifacts, or production build tasks.

### POA-051 - History Export Manifest Profiles

```yaml
plan_unit_id: POA-051
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: History export supports selected-row export, multi-select bundle export, and whole current filtered-view
  export with an identity-preserving manifest. Export formats include archive/zip with manifest, JSON, rendered
  Markdown, rendered HTML, and rendered PDF. Ordinary rendered exports do not silently include raw records or evidence;
  raw records/evidence require an explicit evidence/redaction profile. Manifests preserve row, document, run, artifact,
  evidence, lineage, active filter, archive, and current-project identities.
gui_related: false
gui_classification_reason: Export manifest and package identity are artifact/output contracts, not visual layout.
depends_on:
- OP-027
- CV-295
unblocks:
- ATS-012
acceptance_criteria:
- Live PlanUnit exists in the adjudicated owner doc with reciprocal ledger source_lineage.
- Exact source tokens, negative constraints, owner hints, and user corrections are preserved in PlanUnit metadata.
- No WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks
  are created by this compile.
- "An ordinary rendered export does not silently include raw records or evidence; raw records and evidence require an explicit evidence/redaction profile."
- "An archive or zip export carries a manifest."
- "The manifest preserves row, document, run, artifact, evidence, lineage, active filter, archive and current-project identities."
- "A whole filtered-view export carries the active filter context rather than dropping it."
- "An evidence export run with an explicit evidence/redaction profile for a caller without authority over some material omits secrets, unauthorized provider or account details and evidence outside that caller's permissions, and its manifest lists the redactions and omissions."
validation_surfaces:
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260626-001-feature-name
- python3 scripts/pm-plan-index.py validate
- git diff --check
risk_class: history_export_identity_loss
reasoning_tier: standard
context_scope: history_exports
implementation_surfaces:
- Plans/Project_Output_Artifacts.md
- future History export packages
node_compile_hint:
  mode: history_export_manifest
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260626-001-feature-name:atom-0038
- pldg-20260626-001-feature-name:atom-0039
- pldg-20260626-001-feature-name:atom-0041
- pldg-20260626-001-feature-name:atom-0042
- pldg-20260626-001-feature-name:atom-0062
- chat:history-export-granularity-answer
- chat:history-export-compare-archive-answers
- chat:history-pressure-test-request
- chat:history-pressure-test-defaults-answer
source_atom_ids:
- atom-0038
- atom-0039
- atom-0041
- atom-0042
- atom-0062
decision_refs:
- dec-0006
- dec-0007
- dec-0011
- dec-0012
preserved_exact_tokens:
- all of thodse
- selected-row export
- multi-select bundle export
- whole filtered-view export
- manifest
- current project
- documents
- runs
- artifacts
- evidence
- lineage
- yes, and yes.
- zip+manifest
- JSON
- rendered Markdown/HTML/PDF
- raw records/evidence
- explicit evidence/redaction profile
- permissions/redaction profile details
- 'yes'
negative_constraints:
- Do not limit MVP export to selected-row-only.
- Do not make whole filtered-view export omit the active filter context.
- Do not export history in a way that strips document/run/artifact identities.
- Do not let exported bundles appear cross-project when the History surface is locked to the current project.
- Do not treat exported copies as mutable source records.
- Do not collapse export into only one opaque archive format.
- Do not omit the manifest from archive/zip exports.
- Do not silently include raw records or evidence in ordinary exports.
- Do not bypass permissions or redaction policy when exporting evidence/raw records.
- Do not export secrets, unauthorized provider/account details, or evidence outside the user's permissions.
- Do not omit a manifest of redactions/omissions when evidence export is requested.
owner_hints:
- Plans/Orchestrator_Page.md
- Plans/UI_Command_Catalog.md
- Plans/Runtime_Artifacts_Panel.md
- Plans/Project_Output_Artifacts.md
- Plans/Contracts_V0.md
- Plans/storage-plan.md
- Plans/Permissions_System.md
```

## Additive Correction v4 — Plan And Review Exports (2026-09-03)

`PPROG-015..016`, `PDET-011`. This owner **consumes** Plan and Review exports and does not
re-own Plan content or the shared renderer.

- A Plan export carries the approved document only. An execution report
  (`pm.assistant_plan.execution_report.v1`) is a **separate** versioned artifact keyed to the
  exact `plan_version`, `plan_hash`, and `plan_run_id`, and is never presented as the approved
  Plan. Both are produced by `cmd.chat.plan.export` under `content_kind`.
- PDF output renders video and interactive blocks through their `static_fallback_ref` with the
  caption and a stable artifact reference. A supported block is never silently dropped, and the
  PDF never implies that interactivity survived.
- A missing, stale, denied, or unsupported embed produces an explicit unavailable block in the
  export result, matching what the on-screen block reports. No other artifact version is
  substituted.
- Exporting never alters `plan_hash`.

## Addendum — Project Plan Package and Git (2026-12-02)

### POA-052 - Keep The Managed Project Plan Package Out Of Code Commits

```yaml
plan_unit_id: POA-052
unit_type: requirement
status: accepted
owner_doc: Plans/Project_Output_Artifacts.md
canonical_text: |-
  The Project Plan Package stays canonical in seglog under §§1 and 8. The workspace tree at .puppet-master/project/** is a regenerable staging projection. Teammates and other computers obtain Project-owned plan content through the existing Project Sync and Backbone contract, using its selection and verified currentness rules. A source-control checkout supplies code. With no source-control backend, the Project uses seglog, materialization and export only.

  Bind by the inspected authoritative backend. On an admitted Git writer route, record Git-root-relative exclusions for the W-096 managed paths in the common Git directory's info/exclude (the .git/info/exclude location resolved by git rev-parse --git-path info/exclude). Preserve other rules and deduplicate Puppet Master's entries on rebind across linked worktrees. Use each bound linked worktree's own index for index operations. Edit the tracked .gitignore only at the person's request and disclose an ineffective local exclusion. W-096 owns commit, merge, finalization and promotion admission independently of the local exclusion. On a Jujutsu-authoritative route, JJI-002, JJI-004 and the Jujutsu managed-path addendum govern snapshot and publication exclusion or disclosure before effect when unavailable. Git index actions require an admitted Git writer and retain the colocation fence.

  The package exclusion covers materialized wizard evidence under `.puppet-master/project/evidence/`, while the evidence tracking rule applies to the sibling `.puppet-master/evidence/`.

  When the admitted Git worktree still tracks managed plans, show one notice offering "Stop tracking Puppet Master's plan files" through cmd.source_control.stop_tracking_managed_plans and W-096's pending status, preflight and receipt. Remote clients and headless callers read the same owner status. Keep the workspace staging projection current from seglog while the files remain tracked and report refresh failure.

  A person can explicitly export the plan, requirements or the whole Project Plan Package from an exact approved revision resolved in seglog. Resolve a single plan.md or requirements.md logical document from that revision. If packaged under POA-011 and the Document Packaging Policy, resolve the packaging manifest, reassemble the source shards in manifest order and verify the source digest. Deliver the complete standalone Markdown or requested rendering at the chosen destination with provenance for that approved revision. The whole package selects the complete artifact manifest of that revision, including optional artifacts when present and authorized.

  Reuse POA-051 and OP-049 History selected-row export (cmd.history.export_selected) for an exact plan or requirements document row when export_format and the evidence redaction profile match. Reuse History bundle export (cmd.history.export_bundle) for a selected row set only when it represents the exact approved package manifest, export_format and requested profile. The artifact owner can use the returned export and manifest as the source for delivery when they match the approved revision and selection. History's row operands do not carry a chosen destination or guarantee an entire package. For the chosen-destination operation, cmd.project.plan_package.export is the one artifact-owner route for the three selections. It also produces the export directly from the immutable seglog selection when no exact History operand exists. It uses export_format for direct rendering, with POA-051 manifest and disclosure rules. Neither a filtered History view nor an Assistant Plan or execution-report export substitutes for the requested artifact.

  The export request binds Project identity, approved revision and hash, selection, export_format, explicit destination outside the managed paths, permission and idempotency. Use the History format values zip+manifest, JSON, rendered Markdown, rendered HTML and rendered PDF. Bind export_format to the request digest and existing idempotency result so an exact replay returns the original result and a format change requires a new request identity. Validate the selection, manifest, destination and authority before writing. Exported copies identify the approved source revision and its timestamp. The result shows the chosen destination, approved revision, export time and success or typed refusal. Refuse a missing or stale revision, a denied or unsafe destination, unapproved overwrite, or a failed write without claiming a complete export. A destination inside the code repository follows its ordinary Git rules. The export is a user-owned snapshot.
gui_related: true
gui_classification_reason: The existing Project needs a tracking notice, a consent action, and a user-selected export destination.
split_recommended: false
depends_on: [POA-006, POA-007, POA-008, POA-051, PSB-002, W-096, JJI-004, JJI-023, OP-049]
unblocks: []
acceptance_criteria:
  - Git bind and rebind leave one common exclude entry per managed rule across linked worktrees. Index actions stay in the selected worktree and require the W-096 consent route. Preserve the tracked .gitignore and sibling evidence by default.
  - An inspected Jujutsu binding uses its native exclusion or discloses unavailability before effect. No-source-control binding performs no source-control setup.
  - Each explicit selection resolves the requested approved revision at the chosen destination and reports its revision, time and outcome. A direct single-document export with no History operand reconstructs packaged source in manifest order and verifies its digest before delivery. An exact History selection can reuse the existing producer. A repo destination outside the managed paths follows the user's Git rules.
  - Project sync supplies plan contents to another authorized computer without tracking the staging tree in Git. Local and headless materialization still use seglog when Git or a remote connection is absent.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-project-output-fixtures
  - python3 scripts/pm-plans-verify.py validate-projects-refresh-contracts
  - python3 scripts/pm-plan-index.py validate
  - Future Git binding, tracked-package consent, export provenance, and Project sync fixtures
risk_class: plan_package_accidental_commit_or_stale_export
reasoning_tier: high
context_scope: project_plan_package_git_and_export
implementation_surfaces:
  - Plans/Project_Output_Artifacts.md
  - Plans/WorktreeGitImprovement.md
  - Plans/Project_Sync_and_Backbone.md
  - Plans/Jujutsu_Integration.md
  - Plans/project_system_contracts.schema.json
node_compile_hint: {mode: project_plan_package_git_and_export, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2617
  - /mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md#A11
preserved_exact_tokens:
  - seglog
  - .puppet-master/project/**
  - .git/info/exclude
  - git rev-parse --git-path info/exclude
  - cmd.project.plan_package.export
  - .gitignore
  - Stop tracking Puppet Master's plan files
negative_constraints:
  - Never automatically untrack or delete files from an existing checkout.
  - Apply exclusion only to the W-096 managed paths. Do not create a store, setting or service.
  - Do not treat an exported or tracked copy as canonical.
owner_hints: [Plans/Project_Output_Artifacts.md, Plans/WorktreeGitImprovement.md, Plans/Project_Sync_and_Backbone.md, Plans/MiscPlan.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2617, ContractName:Plans/WorktreeGitImprovement.md#W-096, ContractName:Plans/Project_Sync_and_Backbone.md#PSB-002, ContractName:Plans/Jujutsu_Integration.md#JJI-004, ContractName:Plans/Orchestrator_Page.md#OP-049, ContractName:Plans/Document_Packaging_Policy.md#7
