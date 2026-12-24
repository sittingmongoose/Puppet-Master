# Plan Document System

> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: "Puppet Master" only. This document owns the Plan document layout, PlanUnit standard, lossless conversion protocol, and generated PlanUnit index boundary.

## 0. Scope

This document is the canonical owner for stable PlanUnits, the standard Plan doc layout family, owner/consumer discipline, lossless conversion rules, generated PlanUnit indexes, authoring profiles for new owner docs, and the `gui_related: true|false` field carried by every PlanUnit.

The system is intentionally standard but not rigid for existing migrated docs. Newly created owner docs have a stricter authoring profile so fresh Plans canon starts in a predictable shape instead of inheriting source-preserving migration scaffolding.

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Planning_Ledger_System.md

## 1. Profiles And Standard Document Shape

Plan docs use one of two profile families, and Plan Document System additionally owns the Scoped Assistant Deep Plan PlanUnit Profile (section 4, PDS-021) for scoped Assistant Plan units, which are not Plan docs.

### 1.1 Legacy Converted Plan Profile

The Legacy Converted Plan Profile applies to existing migrated docs and controlled lossless conversion batches. These docs may preserve historical layout, source-preserving sections, migration coverage tables, and doc-type-specific structure when PlanUnits, PlanUnit index coverage, and migration coverage are valid.

Legacy converted docs are not required to adopt the New Plan Authoring Profile heading sequence retroactively. A later cleanup may move a legacy doc to the new profile only through a lossless conversion proof or explicit profile migration.

### 1.2 New Plan Authoring Profile

The New Plan Authoring Profile applies to newly created top-level owner docs under `Plans/*.md` unless an explicit exemption is recorded in the new doc authority note and supported by a PlanUnit or owner-map governance note.

New owner docs must not use `source_preserving_planunit` for new feature content. That mode is reserved for lossless legacy conversion of existing Plans docs and is not an authoring shortcut for fresh canon.

A new owner doc using this profile declares it in the authority preamble with:

```text
> **PlanProfile:** New Plan Authoring Profile
```

An exempted new owner doc must instead record a specific profile exemption in its authority preamble and explain why the standard base layout cannot safely apply.

### 1.3 Required New Plan Base Layout

New Plan Authoring Profile docs use this exact base section order:

1. Compliance / authority note
2. `## 0. Scope`
3. `## 1. Ownership And Consumers`
4. `## 2. Canonical PlanUnits`
5. `## 3. Contracts, Schemas, Events, Or Data Shapes`
6. `## 4. Integration Surfaces`
7. `## 5. Validation And Acceptance`
8. `## 6. Plan-To-Node Readiness`
9. `## 7. Deferred, Retired, Compatibility, And Non-Goals`
10. `## 8. Source Lineage And Governance`

Doc-type modules and appendices may be nested under the required base sections. Non-applicable required sections remain present and state `not_applicable` rather than disappearing, so indexers and future agents can distinguish "not applicable" from "missing."

### 1.4 Shared Standard Shape

A standardized Plan doc uses:

- scope and authority summary;
- owner/consumer map when cross-doc boundaries exist;
- PlanUnits for canonical requirements, constraints, decisions, validation rules, deferred items, compatibility-only notes, and node-relevant hints;
- coverage/disposition tables for migrated material;
- ContractRef annotations for operational requirements under `Plans/DRY_Rules.md`.

Doc-type modules may add UI sections, storage schemas, command tables, event tables, validation matrices, migration notes, or appendices. Non-applicable modules are recorded as `not_applicable` when the omission matters for lossless conversion.

ContractRef: ContractName:Plans/DRY_Rules.md, ContractName:Plans/Plan_Document_System.md

## 2. PlanUnits

### PDS-001 - Plan Document System Ownership

```yaml
plan_unit_id: PDS-001
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: Plans/Plan_Document_System.md owns plan-doc layout, the PlanUnit standard, governance-facing validators, lossless conversion rules, generated indexes, and node-readiness metadata.
gui_related: false
gui_classification_reason: Plan document structure and validators are docs/governance behavior, not GUI work.
depends_on: [PLS-001]
unblocks: [PDS-002, PDS-004, PDS-011, BPM-004]
acceptance_criteria:
  - The doc defines stable PlanUnit fields and layout expectations.
  - Future conversion work can cite this doc as the owner for PlanUnit shape.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - python3 scripts/pm-shard-plans.py --check
risk_class: governance_standard
reasoning_tier: standard
context_scope: all_plans
implementation_surfaces: [Plans/*.md, Plans/.plan_index]
node_compile_hint: {mode: index_owner, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0015
  - source_ref:chat:design-discussion
preserved_exact_tokens: ["Plans/Plan_Document_System.md", "PlanUnit"]
negative_constraints: []
owner_hints: [Plans/Plan_Document_System.md]
```

ContractRef: ContractName:Plans/Plan_Document_System.md

### PDS-002 - Standard But Not Rigid Layout

```yaml
plan_unit_id: PDS-002
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: Existing migrated Plan docs use a base required layout plus doc-type modules. Existing Plans are not forced into one rigid identical skeleton in a single unsafe pass; newly created owner docs use the stricter New Plan Authoring Profile unless explicitly exempted.
gui_related: false
gui_classification_reason: Documentation structure is not GUI implementation work.
depends_on: [PDS-001]
unblocks: [BPM-004, PDS-011]
acceptance_criteria:
  - Conversion inventories distinguish base sections from doc-type modules.
  - Non-applicable modules use not_applicable where needed for proof.
validation_surfaces:
  - Migration inventory coverage map.
  - Pilot conversion validation.
risk_class: migration_safety
reasoning_tier: standard
context_scope: all_plans
implementation_surfaces: [Plans/*.md]
node_compile_hint: {mode: doc_layout_metadata, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0019
  - source_ref:chat:design-discussion
preserved_exact_tokens: ["base required layout", "doc-type modules", "not_applicable", "New Plan Authoring Profile"]
negative_constraints:
  - Do not force all existing Plans into a rigid identical layout in one unsafe pass.
  - Do not let the legacy-conversion profile weaken the required layout for newly created owner docs.
owner_hints: [Plans/Plan_Document_System.md]
```

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

### PDS-003 - PlanUnit Required Fields

```yaml
plan_unit_id: PDS-003
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: Every PlanUnit is a canonical addressable unit with plan_unit_id, unit_type, status, owner_doc, canonical_text, gui_related true/false, source_lineage, depends_on, unblocks, acceptance_criteria, validation_surfaces, risk_class, reasoning_tier, context_scope, implementation_surfaces, and node_compile_hint. A PlanUnit of a plan the Planning Wizard writes for a user also has requirement_refs, acceptance_item_refs and must_call. The first two name requirements and acceptance items of the same plan (PWIZ-113), so a tool can follow a sentence of the user to the check that proves it. requirement_refs is never empty. No sentence of the user asks for a unit that a standing rule demands, so the setup unit names PWIZ-134 there, a driver unit names PWIZ-117, and neither names anything else. Every acceptance item stands in exactly one PlanUnit. A PlanUnit without an acceptance item only binds others, as a decision, a constraint or a contract does. One of its requirements then has an acceptance item in another PlanUnit, and PNC-042 carries it into every request that builds one of its requirements. must_call is the list of PWIZ-130. Each entry has the name, its file and, for code another PlanUnit makes, that PlanUnit. An empty list says that the unit calls nothing. risk_class names the failure the unit guards against. The level of the work, low, medium or high, stands in the WorkNodeRequest (PNC-013).
gui_related: false
gui_classification_reason: The field contract is metadata/governance behavior, not GUI implementation work.
depends_on: [PDS-001, PLS-005]
unblocks: [PDS-006, PNC-002, PNC-004]
acceptance_criteria:
  - Every PlanUnit includes gui_related true/false.
  - Every PlanUnit preserves source_lineage and owner_doc.
  - PlanUnit fields expose enough metadata for generated indexes and future node-readiness.
  - A user's plan does not freeze when a PlanUnit names no requirement, names a standing rule beside a requirement of the user, or has no must_call, when two PlanUnits hold one acceptance item, or when a PlanUnit without an acceptance item names only requirements that no other PlanUnit's acceptance item shows. request_carry_check (PNC-042) reads the three fields again when the plan is compiled.
validation_surfaces:
  - PlanUnit index generator.
  - Node-readiness report generator.
  - Manual coverage audit during migration.
risk_class: indexability
reasoning_tier: standard
context_scope: all_planunits
implementation_surfaces: [Plans/*.md, Plans/.plan_index/plan_units.jsonl]
node_compile_hint: {mode: planunit_schema, create_worknodes: false}
source_lineage:
  - pldg-20260703-001-feature-intake:atom-0004
  - pldg-20260610-001-ledger-plan-system:atom-0021
  - pldg-20260610-001-ledger-plan-system:atom-0022
  - pldg-20260610-001-ledger-plan-system:atom-0032
  - pldg-20260610-001-ledger-plan-system:dec-0004
  - pldg-20260610-001-ledger-plan-system:dec-0009
  - source_ref:chat:design-discussion
  - source_ref:chat:user-gui-classification-correction
source_atom_ids:
  - atom-0004
preserved_exact_tokens: ["PlanUnit", "plan_unit_id", "canonical_text", "gui_related", "depends_on", "unblocks", "risk_class", "reasoning_tier", "context_scope", "node_compile_hint", "GUI", "UI", "icons", "SVGs", "images", "true", "false", "Automatically classify every design atom as gui_related true or false.", "Mark true for GUI/UI/screens/pages/panels/forms/layout/styling/components/icons/SVGs/images/screenshots/user-visible visual presentation.", "The user does not need to label GUI work."]
negative_constraints:
  - Do not require the user to declare whether an item is GUI-related.
  - Do not use a granular surface taxonomy for the bootstrap standard; use a simple boolean.
owner_hints: [Plans/Plan_Document_System.md, Plans/Plan_To_Node_Compilation.md, Plans/Planning_Ledger_System.md]
```

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Plan_To_Node_Compilation.md

### PDS-004 - Lossless Plan Conversion Protocol

```yaml
plan_unit_id: PDS-004
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: Existing Plans convert losslessly by hashing originals, inventorying heading/body spans, mapping every span to a standardized section, PlanUnit, preserved appendix/source block, or explicit disposition, and preserving ContractRef annotations plus anchors or aliases.
gui_related: false
gui_classification_reason: Conversion proof mechanics are not GUI implementation work.
depends_on: [PDS-001, PDS-002]
unblocks: [BPM-004]
acceptance_criteria:
  - Original file hashes are recorded before conversion.
  - Every original heading/body span has a coverage-map disposition.
  - ContractRef annotations, anchors, aliases, exact tokens, negative constraints, compatibility-only notes, and stale/retired dispositions survive conversion.
validation_surfaces:
  - Pre-hash inventory.
  - Coverage map.
  - Post-conversion validators.
risk_class: content_loss
reasoning_tier: high
context_scope: all_plans
implementation_surfaces: [Plans/*.md, future migration inventory]
node_compile_hint: {mode: migration_proof, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0020
  - pldg-20260610-001-ledger-plan-system:q-0002
  - source_ref:chat:design-discussion
  - source_ref:chat:lossless-conversion
preserved_exact_tokens: ["hash originals", "heading/body spans", "coverage map", "ContractRef", "anchors"]
negative_constraints: []
owner_hints: [Plans/Plan_Document_System.md, Plans/Bootstrap_Planning_Migration.md]
```

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

### PDS-005 - Owner Adjudication In PlanUnits

```yaml
plan_unit_id: PDS-005
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: PlanUnits preserve owner_doc, owner_hints, candidate owners when relevant, consumer docs, and adjudication evidence. Ordinary row-level owner ambiguity is resolved during compilation; only true product decisions are returned to Jared.
gui_related: false
gui_classification_reason: Owner routing metadata is not GUI implementation work.
depends_on: [PLS-007]
unblocks: [PDS-006, BPM-004]
acceptance_criteria:
  - PlanUnits expose owner_doc and source_lineage.
  - Ambiguous migrated spans record candidate owners and adjudication evidence before conversion proceeds.
validation_surfaces:
  - Owner map review.
  - DRY Rules lint and ContractRef lint.
risk_class: owner_drift
reasoning_tier: standard
context_scope: cross_doc
implementation_surfaces: [Plans/*.md, Plans/00-plans-index.md]
node_compile_hint: {mode: owner_route_metadata, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0010
  - source_ref:chat:design-discussion
preserved_exact_tokens: ["candidate owners", "consumer docs", "owner adjudication"]
negative_constraints:
  - Do not blindly trust queued owner hints as authority.
  - Do not block on ordinary row-level owner ambiguity.
owner_hints: [Plans/Planning_Ledger_System.md, Plans/Plan_Document_System.md]
```

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/DRY_Rules.md

### PDS-006 - Generated PlanUnit Index Boundary

```yaml
plan_unit_id: PDS-006
unit_type: constraint
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: Standardized Plans may generate plan_units.jsonl, doc_cards.json, dependencies.json, acceptance_units.jsonl, coverage_report.json, and node_readiness_report.json under Plans/.plan_index/. This indexing phase catalogs PlanUnits, gui_related metadata, dependencies, validation status, blockers, readiness, receipt/ref availability, and compiler contract state for Plan/PlanUnit consumers such as Node Graph and Run Graph; it assesses readiness only and does not create WorkNodes or executable build tasks.
gui_related: false
gui_classification_reason: Index generation and readiness reporting are backend/governance behavior.
depends_on: [PDS-003, PDS-004]
unblocks: [PNC-004]
acceptance_criteria:
  - Generated indexes include gui_related true/false for every indexed PlanUnit.
  - Plan/PlanUnit readiness projections preserve blockers, validation status, gui_related inheritance, receipt status or receipt/ref availability, and compiler contract state for consumer surfaces.
  - node_readiness_report analyzes future conversion readiness only.
  - No WorkNodes or executable build queues are produced by the index phase.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Future PlanUnit index generator checks.
  - Future node-readiness report checks.
risk_class: execution_boundary
reasoning_tier: standard
context_scope: plan_index
implementation_surfaces: [Plans/.plan_index/plan_units.jsonl, Plans/.plan_index/doc_cards.json, Plans/.plan_index/dependencies.json, Plans/.plan_index/acceptance_units.jsonl, Plans/.plan_index/coverage_report.json, Plans/.plan_index/node_readiness_report.json]
node_compile_hint: {mode: readiness_only, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0026
  - pldg-20260610-001-ledger-plan-system:atom-0031
  - pldg-20260610-001-ledger-plan-system:dec-0010
  - pldg-20260610-001-ledger-plan-system:corr-0002
  - pldg-20260616-002-orchestrator-goal-runtime-flow:atom-0070
  - source_ref:chat:design-discussion
  - source_ref:chat:user-node-readiness-correction
preserved_exact_tokens: ["Plans/.plan_index/plan_units.jsonl", "doc_cards.json", "dependencies.json", "node_readiness_report.json", "PlanUnit index", "node-readiness report", "PlanUnit", "Node Graph", "Run Graph", "readiness", "blockers", "gui_related", "receipt status", "compiler contract", "Do not create WorkNodes"]
negative_constraints:
  - Do not create WorkNodes from the PlanUnit index phase.
  - Do not create WorkNodes or executable build tasks during PlanUnit indexing.
  - Do not generate NodeSeed candidates unless the Plan_To_Node_Compilation contract explicitly defines that candidate artifact.
owner_hints: [Plans/Plan_Document_System.md, Plans/Plan_To_Node_Compilation.md, Plans/Bootstrap_Planning_Migration.md]
```

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Plan_To_Node_Compilation.md

### PDS-007 - GUI Classification Field And Native Setting Surface

```yaml
plan_unit_id: PDS-007
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: Every PlanUnit carries a simple agent-inferred gui_related boolean. Native Puppet Master should expose a simple setting such as "use different model for GUI elements?" so gui_related work can route to a configured GUI model when enabled.
gui_related: true
gui_classification_reason: This PlanUnit includes the user-visible native setting/control surface.
depends_on: [PDS-003]
unblocks: [PNC-005]
acceptance_criteria:
  - PlanUnits use only gui_related true/false for GUI routing metadata.
  - Product UI exposes a simple setting rather than a granular GUI/UI/icon/image taxonomy.
validation_surfaces:
  - Future settings UI review.
  - PlanUnit index field coverage.
risk_class: user_visible_settings
reasoning_tier: standard
context_scope: planunit_metadata_and_settings
implementation_surfaces: [Plans/*.md, future Settings UI]
node_compile_hint: {mode: route_metadata_for_future_runtime, create_worknodes: false}
source_lineage:
  - pldg-20260703-001-feature-intake:atom-0004
  - pldg-20260610-001-ledger-plan-system:atom-0032
  - pldg-20260610-001-ledger-plan-system:atom-0033
  - pldg-20260610-001-ledger-plan-system:dec-0009
  - pldg-20260610-001-ledger-plan-system:corr-0003
  - source_ref:chat:user-gui-classification-correction
  - source_ref:chat:user-gui-routing-native-setting
source_atom_ids:
  - atom-0004
preserved_exact_tokens: ["gui_related", "use different model for GUI elements?", "GUI model", "user won't know what is gui or ui or icons", "llm should just determine", "tagging it as GUI is enough", "Automatically classify every design atom as gui_related true or false.", "The user does not need to label GUI work."]
negative_constraints:
  - Do not require the user to declare whether an item is GUI-related.
  - Do not expose a highly granular GUI/UI/icon/image routing taxonomy in the product UI.
owner_hints: [Plans/Plan_Document_System.md, Plans/Plan_To_Node_Compilation.md]
```

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Plan_To_Node_Compilation.md


### PDS-008 - PlanUnit Block Grammar And Field Semantics

```yaml
plan_unit_id: PDS-008
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: A PlanUnit block is a fenced YAML block containing exactly one mapping with unique keys. Each PlanUnit is extracted from live non-pipeline Plans docs into generated indexes. Required fields keep stable identity, lifecycle status, owner_doc, canonical_text, gui_related, source_lineage, dependency edges, acceptance criteria, validation surfaces, risk_class, reasoning_tier, context_scope, implementation_surfaces, and node_compile_hint machine-readable.
gui_related: false
gui_classification_reason: PlanUnit grammar and extraction rules are metadata/governance behavior, not GUI implementation work.
depends_on: [PDS-003, PLS-010]
unblocks: [PDS-006, PNC-002, PNC-004]
acceptance_criteria:
  - PlanUnit YAML parse errors and duplicate keys fail validation.
  - Generated indexes preserve every required PlanUnit field without rewriting canonical_text.
  - Existing explanatory prose can remain outside PlanUnits, but canonical requirements/decisions/constraints must become PlanUnits during conversion.
validation_surfaces:
  - python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/<ledger_id>
  - Future PlanUnit index generator validation.
risk_class: indexability
reasoning_tier: standard
context_scope: all_planunits
implementation_surfaces: [Plans/*.md, Plans/ledgers/v2/schemas/plan_unit.schema.json, Plans/.plan_index/plan_units.jsonl]
node_compile_hint: {mode: planunit_block_grammar, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0037
  - source_ref:chat:implementation-readiness-review
preserved_exact_tokens: ["```yaml", "plan_unit_id", "unit_type", "status", "owner_doc", "canonical_text", "gui_related", "source_lineage", "depends_on", "unblocks", "acceptance_criteria", "validation_surfaces", "risk_class", "reasoning_tier", "context_scope", "implementation_surfaces", "node_compile_hint"]
negative_constraints:
  - Do not allow duplicate YAML keys that silently overwrite fields.
owner_hints: [Plans/Plan_Document_System.md]
```

ContractRef: ContractName:Plans/Plan_Document_System.md

### PDS-009 - Standard Plan Document Layout Contract

```yaml
plan_unit_id: PDS-009
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: Standardized Plan docs use a base layout with compliance/authority, scope, architecture or standard summary, PlanUnits, applicable doc-type modules, migration or compilation coverage, and governance/validation notes. Doc-type modules may be marked not_applicable when a section would otherwise imply missing content. Existing docs convert to this layout only through a lossless inventory and pilot/batch workflow.
gui_related: false
gui_classification_reason: Plan document layout is not GUI implementation work.
depends_on: [PDS-002, PDS-004, PDS-011]
unblocks: [BPM-004, PDS-012]
acceptance_criteria:
  - The converter can identify where each original span lands in the standardized layout.
  - Required layout sections are present or have explicit not_applicable disposition when relevant.
  - Doc-type modules do not force unnatural content into unrelated owner docs.
validation_surfaces:
  - Migration inventory coverage map.
  - Pilot conversion report.
  - Post-conversion plan validators.
risk_class: migration_safety
reasoning_tier: standard
context_scope: all_plans
implementation_surfaces: [Plans/*.md, Plans/.plan_migration]
node_compile_hint: {mode: standardized_doc_layout, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0038
  - source_ref:chat:implementation-readiness-review
preserved_exact_tokens: ["compliance", "scope", "PlanUnits", "doc-type modules", "not_applicable", "migration coverage", "governance/validation"]
negative_constraints:
  - Do not rewrite all Plans into one rigid skeleton without doc-type modules.
owner_hints: [Plans/Plan_Document_System.md, Plans/Bootstrap_Planning_Migration.md]
```

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

### PDS-010 - Lossless Migration Artifact Contract

```yaml
plan_unit_id: PDS-010
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: >-
  Lossless conversion of existing Plans must produce migration artifacts before
  broad edits: inventory.json, original_hashes.json, span_map.jsonl,
  coverage_map.jsonl, anchor_aliases.json, pilot_report.json,
  batch_report.jsonl, and validation_report.json under a run-scoped migration
  directory. These artifacts prove every original heading/body span is preserved,
  moved, converted to a PlanUnit, placed in an appendix/source block, or
  explicitly dispositioned.
gui_related: false
gui_classification_reason: Migration proof artifacts are not GUI implementation work.
depends_on: [PDS-004, PDS-009]
unblocks: [BPM-004]
acceptance_criteria:
  - No broad conversion starts until original hashes, span map, and coverage map exist.
  - Every original span has exactly one final disposition or an explicit split disposition.
  - A pilot report passes before batch conversion continues.
validation_surfaces:
  - Plans/.plan_migration/<run_id>/coverage_map.jsonl
  - Plans/.plan_migration/<run_id>/validation_report.json
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: content_loss
reasoning_tier: high
context_scope: all_plans
implementation_surfaces: [Plans/.plan_migration, Plans/*.md]
node_compile_hint: {mode: migration_artifact_contract, create_worknodes: false}
source_lineage:
  - pldg-20260610-001-ledger-plan-system:atom-0038
  - source_ref:chat:implementation-readiness-review
preserved_exact_tokens: ["inventory.json", "original_hashes.json", "span_map.jsonl", "coverage_map.jsonl", "anchor_aliases.json", "pilot_report.json", "batch_report.jsonl", "validation_report.json"]
negative_constraints:
  - Do not delete or semantically change original content without coverage-map proof.
owner_hints: [Plans/Plan_Document_System.md, Plans/Bootstrap_Planning_Migration.md]
```

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

### PDS-011 - Plan Authoring Profiles

```yaml
plan_unit_id: PDS-011
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: Plan_Document_System.md defines two Plan document profiles and a third PlanUnit profile that is not a Plan doc profile, the Scoped Assistant Deep Plan PlanUnit Profile (section 4, PDS-021). Legacy Converted Plan Profile docs may preserve historical migrated layout when PlanUnits, indexes, and coverage are valid. New Plan Authoring Profile docs are newly created Plans/*.md owner docs and must use the standard base layout unless explicitly exempted.
gui_related: false
gui_classification_reason: Plan authoring profiles are documentation/governance behavior, not GUI implementation work.
depends_on: [PDS-001, PDS-002]
unblocks: [PDS-012, PDS-013, BPM-002]
acceptance_criteria:
  - Existing migrated docs can retain historical layout under the Legacy Converted Plan Profile when PlanUnit and coverage validation pass.
  - Newly created top-level owner docs under Plans/*.md use the New Plan Authoring Profile unless an explicit exemption is recorded.
  - The two document profiles do not create a peer alternative for new docs to use source-preserving migration scaffolding.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Manual plan review for profile declarations and exemptions.
risk_class: authoring_drift
reasoning_tier: standard
context_scope: all_plans
implementation_surfaces: [Plans/*.md, Plans/Plan_Document_System.md, Plans/bootstrap/Codex_Prompts.md]
node_compile_hint: {mode: plan_profile_contract, create_worknodes: false}
source_lineage:
  - source_ref:chat:2026-06-13-new-plan-authoring-profile-goal
preserved_exact_tokens: ["Legacy Converted Plan Profile", "New Plan Authoring Profile", "Plans/*.md", "standard base layout"]
negative_constraints:
  - Do not re-convert existing Plans solely to satisfy the New Plan Authoring Profile.
  - Do not treat legacy converted layout compatibility as permission for newly created owner docs to skip the standard base layout.
owner_hints: [Plans/Plan_Document_System.md]
```

ContractRef: ContractName:Plans/Plan_Document_System.md

### PDS-012 - New Plan Authoring Base Layout

```yaml
plan_unit_id: PDS-012
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: >-
  New Plan Authoring Profile docs use this required base layout in order:
  Compliance / authority note, 0. Scope, 1. Ownership And Consumers,
  2. Canonical PlanUnits, 3. Contracts, Schemas, Events, Or Data Shapes,
  4. Integration Surfaces, 5. Validation And Acceptance, 6. Plan-To-Node
  Readiness, 7. Deferred, Retired, Compatibility, And Non-Goals, and
  8. Source Lineage And Governance.
gui_related: false
gui_classification_reason: Required Plan doc headings are documentation/governance behavior, not GUI implementation work.
depends_on: [PDS-011, PDS-009]
unblocks: [PDS-013]
acceptance_criteria:
  - A newly created owner doc declares the New Plan Authoring Profile in its compliance/authority preamble.
  - Required base sections appear in the canonical order with the specified headings.
  - Non-applicable sections remain present and state not_applicable rather than disappearing.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - Manual review during ledger-to-Plans compilation.
risk_class: layout_drift
reasoning_tier: standard
context_scope: new_owner_docs
implementation_surfaces: [Plans/*.md, Plans/bootstrap/Codex_Prompts.md]
node_compile_hint: {mode: new_plan_authoring_layout, create_worknodes: false}
source_lineage:
  - source_ref:chat:2026-06-13-new-plan-authoring-profile-goal
preserved_exact_tokens: ["Compliance / authority note", "0. Scope", "1. Ownership And Consumers", "2. Canonical PlanUnits", "3. Contracts, Schemas, Events, Or Data Shapes", "4. Integration Surfaces", "5. Validation And Acceptance", "6. Plan-To-Node Readiness", "7. Deferred, Retired, Compatibility, And Non-Goals", "8. Source Lineage And Governance", "not_applicable"]
negative_constraints:
  - Do not omit a required New Plan base section merely because the section has no applicable content.
owner_hints: [Plans/Plan_Document_System.md]
```

ContractRef: ContractName:Plans/Plan_Document_System.md

### PDS-013 - New Plan Layout Validation Boundary

```yaml
plan_unit_id: PDS-013
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: Plan layout validation applies strictly to docs that explicitly declare the New Plan Authoring Profile. Legacy converted docs are not failed for historical layout. New profile docs must not contain source_preserving_planunit mode for new feature content.
gui_related: false
gui_classification_reason: Layout validation is governance/tooling behavior, not GUI implementation work.
depends_on: [PDS-012, PDS-006]
unblocks: []
acceptance_criteria:
  - The validator can identify New Plan Authoring Profile docs by an explicit authority-preamble marker.
  - The validator checks required base heading order only for New Plan Authoring Profile docs.
  - Legacy converted docs are not failed for preserving historical layout.
  - New profile docs fail validation if they use source_preserving_planunit.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: false_layout_failure
reasoning_tier: standard
context_scope: plan_index_validation
implementation_surfaces: [scripts/pm-plan-index.py, Plans/*.md]
node_compile_hint: {mode: new_profile_layout_validator, create_worknodes: false}
source_lineage:
  - source_ref:chat:2026-06-13-new-plan-authoring-profile-goal
preserved_exact_tokens: ["New Plan Authoring Profile", "source_preserving_planunit", "Legacy Converted Plan Profile"]
negative_constraints:
  - Do not fail existing legacy-converted docs for historical layout.
  - Do not use source_preserving_planunit for new feature content.
owner_hints: [Plans/Plan_Document_System.md]
```

ContractRef: ContractName:Plans/Plan_Document_System.md

### PDS-014 - Semantic Finding Key And Closure Matrix Validator

```yaml
plan_unit_id: PDS-014
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: >-
  Semantic audit findings use a stable deterministic finding_key derived from
  finding_family, ledger_id, source_atom_ids, plan_unit_ids, owner_docs,
  detail_keys, and exact_tokens. Each audit finding records finding_family,
  ledger_id, source_atom_ids, plan_unit_ids, owner_docs, detail_keys,
  exact_tokens, repair_required:boolean,
  finding_level:blocker|warning|observation, and deterministic sfk finding_key;
  audit-id, row-number, and
  prose-order keys are invalid. Audits write audit_scope_manifest.jsonl with
  deterministic check_id rows for the closed-world audit universe and every row
  must be classified before completion. Repair cycles write
  repair_closure_matrix.jsonl only when at least one source row has
  repair_required=true, and close only those actionable rows as repaired,
  false_positive, explicitly_deferred, source_lineage_only, not_for_plan,
  stale_retired, or blocked_requires_user_decision; reopened is reserved for a
  previously closed finding whose source atom, PlanUnit, owner evidence, or
  closure evidence changed. Before repair edits, repair_impact_matrix.jsonl maps
  each actionable source row to synchronized files, PlanUnits, schemas,
  dependency edges, owner refs, ledger projection fields, index artifacts, and
  governance artifacts. Repair must refuse/no-op when the latest audit has zero
  repair_required rows, and must not revalidate previously_closed rows or create
  registry rows for repair_required=false observations. The
  scripts/pm-audit-closure.py validator checks the global registry JSONL,
  required fields, duplicate open finding_keys, invalid closure_status values,
  missing evidence refs, reopened rows, audit source finding identity,
  cross-artifact audit_id/ledger_id/baseline_ref/subject_ref/observation_ref,
  status versus repair_required_count, complete audit_scope_manifest coverage,
  repair_impact_matrix coverage and post-repair drift proof, matrix
  source_artifact/source_row coverage for actionable rows, closure evidence,
  closure reasons, registry_closure_id linkage, and per-audit closure matrix
  completeness across semantic_risks.jsonl, atom_fidelity_matrix.jsonl,
  planunit_source_claims.jsonl, owner_routing_findings.jsonl,
  ledger_consistency.json, and validator_results.json by default.
gui_related: false
gui_classification_reason: Finding identity, closure matrices, and validators are docs/governance behavior, not GUI implementation work.
depends_on:
  - PDS-003
  - PLS-012
unblocks: []
acceptance_criteria:
  - The finding_key algorithm is deterministic and excludes volatile audit prose.
  - New audit finding rows include repair_required:boolean and finding_level:blocker|warning|observation.
  - Audit finding rows fail validation unless finding_family, ledger_id, source_atom_ids, plan_unit_ids, owner_docs, detail_keys, exact_tokens, repair_required, finding_level, and deterministic sfk finding_key are present.
  - audit_scope_manifest.jsonl rows fail validation when check_id is unstable, required check families are missing, or any row is unclassified.
  - Audit source artifacts fail validation when audit_id, ledger_id, baseline_ref, subject_ref, or observation_ref disagree with audit_report.json.
  - audit_report.json fails validation when status and repair_required_count disagree with computed source-artifact findings.
  - repair_impact_matrix.jsonl is mandatory when repair_required=true rows exist and must cover every actionable source row before repair can certify.
  - repair_impact_matrix.jsonl rows fail validation when post-repair semantic audit proof does not cover original scope and impact rows, repair_required_count is nonzero, or schema identity, reciprocal lineage, dependencies, owner routing, or ledger projections drifted.
  - repair_closure_matrix.jsonl is mandatory only when repair_required=true rows exist and covers every actionable source row selected for repair.
  - Warning-only audits with repair_required=false are terminal PASS_WITH_WARNINGS and do not require repair closure rows.
  - previously_closed, exact_present, equivalent_with_evidence, ordinary validator warnings, and audit-artifact wording rows do not require closure rows.
  - Repairs with zero actionable rows no-op without creating registry rows or modifying repo state.
  - Registry rows fail validation when required fields, evidence refs, allowed statuses, or hash-backed reopen rules are missing.
  - Repair closure matrix rows fail validation when source_artifact, source_row, finding_key, closure_status, closure_evidence, closure_reason, or registry_closure_id linkage is missing.
  - Reopened registry rows fail validation unless they reference a prior closed finding_key and prove changed source/PlanUnit/owner/closure hashes.
  - Duplicate open finding_keys fail validation while historical closed rows can remain durable evidence.
  - For the 55 June 2026 audit directories that PLS-026 names, the legacy format rule reports the format and schema-evolution errors PLS-026 lists as warnings; every other check above still fails them, and no missing closure row is excused.
validation_surfaces:
  - python3 scripts/pm-audit-closure.py validate
  - python3 scripts/pm-audit-closure.py validate --audit-dir Plans/.audits/<audit_id> --require-closure-matrix
  - python3 -m unittest tests/test_pm_audit_closure.py
risk_class: false_repair_completion
reasoning_tier: high
context_scope: bootstrap_audit_repair
implementation_surfaces:
  - scripts/pm-audit-closure.py
  - tests/test_pm_audit_closure.py
  - Plans/.audits/_semantic_closure_registry.jsonl
  - Plans/.audits/audit-*/audit_scope_manifest.jsonl
  - Plans/.audits/audit-*/repair_impact_matrix.jsonl
  - Plans/.audits/audit-*/repair_closure_matrix.jsonl
  - Plans/bootstrap/Codex_Prompts.md
node_compile_hint:
  mode: audit_closure_validator
  create_worknodes: false
source_lineage:
  - source_ref:chat:2026-06-17-semantic-closure-registry-support
preserved_exact_tokens:
  - "finding_key"
  - "finding_family"
  - "source_atom_ids"
  - "plan_unit_ids"
  - "owner_docs"
  - "detail_keys"
  - "exact_tokens"
  - "repair_closure_matrix.jsonl"
  - "source_artifact"
  - "source_row"
  - "registry_closure_id"
  - "repair_required"
  - "finding_level"
  - "audit_scope_manifest.jsonl"
  - "check_id"
  - "audit_id"
  - "baseline_ref"
  - "subject_ref"
  - "observation_ref"
  - "repair_impact_matrix.jsonl"
  - "post_repair_semantic_audit"
  - "blocker"
  - "warning"
  - "observation"
  - "ledger_consistency.json"
  - "validator_results.json"
  - "duplicate open finding_keys"
  - "closure_status"
  - "reopen_hash_changes"
  - "reopened"
  - "previously_closed"
  - "PASS_WITH_WARNINGS"
negative_constraints:
  - Do not use audit_id, row number, or prose order as the finding identity.
  - Do not accept incomplete or unclassified audit_scope_manifest.jsonl rows.
  - Do not accept source findings whose audit_id, ledger_id, baseline_ref, subject_ref, or observation_ref disagree with audit_report.json.
  - Do not certify repair without repair_impact_matrix.jsonl coverage for actionable rows.
  - Do not certify repair when post-repair semantic audit proof shows schema identity, reciprocal lineage, dependency, owner routing, or ledger projection drift.
  - Do not claim repair completion with green validators alone when repair_required=true rows lack closure rows.
  - Do not require or generate closure rows for repair_required=false rows.
  - Do not revalidate previously_closed rows as fresh repair work.
  - Do not reopen a finding without changed source/canonical/evidence hashes or a blocked/reopened status.
  - Do not validate only semantic_risks.jsonl when atom, PlanUnit, owner-routing, ledger-consistency, or validator audit artifacts contain repair_required=true rows.
owner_hints:
  - Plans/Plan_Document_System.md
  - Plans/Planning_Ledger_System.md
```

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Planning_Ledger_System.md

## 3. Compilation Coverage

| Ledger atom | Disposition |
| --- | --- |
| atom-0015 | PDS-001 |
| atom-0019 | PDS-002 |
| atom-0020 | PDS-004; BPM-004 owns migration sequencing. |
| atom-0021 | PDS-003 |
| atom-0022 | PDS-003; PNC-002 consumes compiler-facing fields. |
| atom-0026 | PDS-006 |
| atom-0031 | PDS-006 |
| atom-0032 | PDS-003, PDS-007 |
| atom-0033 | PDS-007; PNC-005 owns runtime inheritance. |
| q-0002 | Captured in PDS-004/BPM-004 as a non-blocking future migration choice: "Which representative pilot Plan doc should be converted first?" Disposition remains "Codex should choose after inventory; likely a substantial owner/consumer doc rather than a tiny addendum." |
| source_ref:chat:2026-06-13-new-plan-authoring-profile-goal | PDS-011, PDS-012, PDS-013 |
| source_ref:chat:2026-06-17-semantic-closure-registry-support | PDS-014; PLS-012 owns the durable registry/reopen policy. |

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Bootstrap_Planning_Migration.md

## Ledger Compile Addendum - pldg-20260617-001-plans-to-code-handoff

### PDS-015 - Owner Consumer Reference Scan Gate

```yaml
plan_unit_id: PDS-015
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: >-
  Ledger-to-Plans compiles that change owner contracts must account for direct owner docs, consumer docs, and reference/index/UI/wiring docs. The compile records touched concepts, reference scan terms, updated docs, no-update evidence, and deferred evidence. The former broad Plan Wizard rename deferral is superseded by the 2026-06-18 PRD Builder and Planning Wizard owner map; new active content uses Planning Wizard terminology, while retained Plan Wizard and Chain Wizard tokens require explicit historical/source-lineage or compatibility disposition. Completion claims for such compiles must include a reference/backlink scan result or an audit artifact that proves every direct reference was updated, intentionally unchanged, or explicitly deferred. Post-compile audit/index closure validates the updated Plans, repairs exact-detail drift before indexing, regenerates only Plans/.plan_index after Plans are stable, reports governance_status, and runs governance seal only when explicitly asked.
  Post-compile repair must validate the PlanUnit index inputs, do not run PlanCompile, preserve backlinks, index docs, UI command docs, wiring, and crosswalks, and honor: Do not update only the obvious owner docs while leaving stale references in consumer/index/UI docs. It also preserves: Do not do an uncontrolled whole-repo rename as part of this compile; do not leave direct contradictions in touched sections.
gui_related: false
gui_classification_reason: Reference scan gates and compile closure evidence are plan-document governance behavior.
depends_on: [PDS-014]
unblocks: []
acceptance_criteria:
  - Owner, consumer, reference/index/UI, and wiring docs are accounted for after owner contract edits.
  - Direct references are updated, intentionally unchanged with evidence, or explicitly deferred.
  - Active owner and consumer prose uses Planning Wizard after the 2026-06-18 owner map; retained Plan Wizard or Chain Wizard tokens are historical/source-lineage or compatibility-only.
  - Post-compile closure validates Plans first, repairs exact-detail drift before index generation, regenerates only Plans/.plan_index, and does not seal governance without an explicit request.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py run-gates
  - future owner_routing_findings.jsonl audit
risk_class: stale_reference_drift
reasoning_tier: high
context_scope: ledger_to_plans_reference_scan
implementation_surfaces: [Plans/Plan_Document_System.md, Plans/Planning_Ledger_System.md, Plans/00-plans-index.md]
node_compile_hint: {mode: owner_consumer_reference_scan_gate, create_worknodes: false}
source_lineage:
  - pldg-20260617-001-plans-to-code-handoff:atom-0059
  - pldg-20260617-001-plans-to-code-handoff:atom-0062
  - pldg-20260617-001-plans-to-code-handoff:atom-0063
  - pldg-20260617-001-plans-to-code-handoff:atom-0064
  - pldg-20260617-001-plans-to-code-handoff:dec-0027
  - pldg-20260617-001-plans-to-code-handoff:dec-0028
  - pldg-20260617-001-plans-to-code-handoff:corr-0010
preserved_exact_tokens:
  - "reference/backlink scan"
  - "touched concepts"
  - "direct references"
  - "backlinks"
  - "index docs"
  - "UI command docs"
  - "wiring"
  - "crosswalks"
  - "no-update evidence"
  - "deferred rename"
  - "owner prose"
  - "consumer docs"
  - "reference/index/UI docs"
  - "directly reference"
  - "broad Plan Wizard rename remains deferred"
  - "Planning Wizard"
  - "post-compile audit/index"
  - "repairs exact-detail drift"
  - "Plans/.plan_index"
  - "governance_status"
negative_constraints:
  - Do not claim ledger-to-Plans compile complete until reference scan results are recorded.
  - Do not do an uncontrolled whole-repo rename as part of this compile.
  - Do not leave direct contradictions in touched sections.
  - Do not run governance seal unless explicitly asked.
compatibility_only_notes:
  - Pre-rename Plan Wizard and Chain Wizard tokens may remain in source_lineage, preserved_exact_tokens, historical migration notes, and compatibility aliases only.
stale_retired_dispositions:
  - The old Plan Wizard redesign deferred framing is superseded by the 2026-06-18 PRD Builder and Planning Wizard owner map.
owner_hints:
  - Plans/Plan_Document_System.md
  - Plans/Planning_Ledger_System.md
  - Plans/00-plans-index.md
```

ContractRef: ContractName:Plans/Plan_Document_System.md, ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/00-plans-index.md


## Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260618-001-prd-planning-wizard` into this existing owner or consumer doc. It does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### PDS-016 - Planning Implementation Readiness And Claim Traceability

```yaml
plan_unit_id: PDS-016
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: 'The primary PRD contains Summary, Problem or Opportunity, Goals, Users or Actors, Scope, Non-Goals, Functional Requirements, Non-Functional Requirements, UX Expectations, Data or Integration or Environment Constraints, Acceptance Criteria, Assumptions, Risks and Dependencies, Open Questions, and Source Notes. At topic closure, a separate Overseer conversion agent transforms accepted topic ledger records into a versioned Topic Plan Draft or PlanUnit candidates with exact source lineage, assumptions, open non-blocking items, and cross-topic impacts. After required topics are Ready, a fresh Overseer agent reconciles topic drafts into a coherent Final Plan Pack, resolves duplicates and owner boundaries, and computes cross-topic dependencies, consistency, and compile readiness. A small plan takes the one pass of Plans/Planning_Wizard.md#PWIZ-028 instead. Images are supporting references; any requirement, decision, constraint, flow, or acceptance implication introduced by an image must also be written into the
  planning ledger and canonical Plan text. Final Plan Pack audit covers PRD and ledger fidelity, exact details, unsupported inventions, owner and consumer placement, cross-topic conflicts, implementation readiness, testing readiness, security/data/permissions consistency, repository currentness, source lineage, schemas, mechanics, and future compile readiness. Implementation readiness requires behavior, actors and identity, data and state transitions, edge and failure cases, permissions, currentness and idempotency, UI commands and states where applicable, adapters and side effects, validation surfaces, acceptance evidence, dependencies, and handoff contracts. Every material plan and compile claim must trace to an Approved PRD Pack, user planning answer, accepted Planning Amendment, repository fact, reference artifact, explicit system policy, or recorded assumption; unsupported invented claims are audit defects. Create Plans/PRD_Builder.md and
  Plans/Planning_Wizard.md using the New Plan Authoring Profile and make them authoritative owners for their respective finished-product workflows. Run a doc-impact pass over Assistant Chat, Goal Runtime, Planning Ledger, Plan Document, Plan Compile, Automated Testing, Executor, Orchestrator, Personas, Models, FileSafe, Git/worktree, GitHub, permissions, contracts, commands, GUI, wiring, artifacts, indexes, and reference docs.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: implementation_readiness
reasoning_tier: high
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Plan_Document_System.md
- Plans/PRD_Builder.md
- Plans/Planning_Wizard.md
- Plans/Plan_To_Node_Compilation.md
- Plans/00-plans-index.md
- Plans/Crosswalk.md
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0024
- pldg-20260618-001-prd-planning-wizard:atom-0058
- pldg-20260618-001-prd-planning-wizard:atom-0063
- pldg-20260618-001-prd-planning-wizard:atom-0066
- pldg-20260618-001-prd-planning-wizard:atom-0132
- pldg-20260618-001-prd-planning-wizard:atom-0141
- pldg-20260618-001-prd-planning-wizard:atom-0142
- pldg-20260618-001-prd-planning-wizard:atom-0158
- pldg-20260618-001-prd-planning-wizard:atom-0160
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/02-prd-builder.md#SRC-PRD
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/03-planning-wizard.md#SRC-PLANNING
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/07-audit-readiness-and-safety.md#SRC-AUDIT
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/10-doc-and-contract-impact.md#SRC-IMPACT
source_atom_ids:
- atom-0024
- atom-0058
- atom-0063
- atom-0066
- atom-0132
- atom-0141
- atom-0142
- atom-0158
- atom-0160
decision_refs:
- dec-0008
- dec-0012
- dec-0028
- dec-0029
correction_refs:
- corr-0008
preserved_exact_tokens:
- Functional Requirements
- Non-Functional Requirements
- Acceptance Criteria
- Open Questions
- Source Notes
- Topic Plan Draft
- topic closure
- Overseer
- Final Plan Pack
- cross-topic integration
- supporting reference
- text remains canonical
- semantic fidelity
- implementation readiness
- source lineage
- behavior
- state transitions
- failure cases
- idempotency
- acceptance evidence
- traceability
- unsupported claim
- Plans/PRD_Builder.md
- Plans/Planning_Wizard.md
- PlanProfile
- doc-impact pass
negative_constraints:
- Do not leave a material requirement only inside an image.
- Do not certify invented planning details with no source or explicit assumption.
owner_hints:
- Plans/PRD_Builder.md
- Plans/Plan_Document_System.md
- Plans/Planning_Wizard.md
- Plans/Plan_To_Node_Compilation.md
- Plans/00-plans-index.md
- Plans/Crosswalk.md
- Plans/Wiring_Matrix.md
```

### PDS-017 - Retired Compatibility Retrieval Exclusion

```yaml
plan_unit_id: PDS-017
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: 'Retired compatibility/source-lineage documents may remain in Plans for auditability, but active product, runtime, implementation, RAG, and search consumers must not retrieve them as current authority. Plans/chain-wizard.md and Plans/chain-wizard-flexibility.md are retained only as compatibility and source-lineage evidence after the PRD Builder and Planning Wizard owner map; product search, runtime-contract search, Plan Compile retrieval, and implementation-agent context builders must exclude those paths or label returned snippets as retired compatibility evidence before use. The exclusion choice is represented in Plans/prd_planning_runtime_contracts.json and validated by scripts/pm-prd-planning-runtime-validate.py; compacting either file to tombstone-only form remains a separate owner decision, not a prerequisite for this bounded repair.'
gui_related: false
gui_classification_reason: Search/index/retrieval governance, not visual presentation.
depends_on: [PDS-016, PNC-018]
unblocks: []
acceptance_criteria:
- Retired Chain Wizard docs are listed in the runtime contract packet retired_search_exclusions.
- Active PRD Builder and Planning Wizard owner docs remain the product authority.
- Compatibility snippets from retired docs cannot be consumed as current runtime/implementation instructions.
validation_surfaces:
- python3 scripts/pm-plans-verify.py validate-prd-planning-runtime-contracts
- python3 scripts/pm-plans-verify.py run-gates
risk_class: stale_legacy_retrieval
reasoning_tier: standard
context_scope: retired_compatibility_search_exclusion
implementation_surfaces:
- Plans/Plan_Document_System.md
- Plans/00-plans-index.md
- Plans/prd_planning_runtime_contracts.json
- scripts/pm-prd-planning-runtime-validate.py
node_compile_hint:
  mode: retired_retrieval_exclusion_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/chain-wizard.md
- Plans/chain-wizard-flexibility.md
- Plans/PRD_Builder.md#PRDB-001
- Plans/Planning_Wizard.md#PWIZ-001
- external_report:PRD_Planning_Runtime_Second_Sweep/IR-019
preserved_exact_tokens:
- Chain Wizard
- compatibility/source-lineage
- retired_search_exclusions
- PRD Builder
- Planning Wizard
negative_constraints:
- Do not use retired Chain Wizard docs as active product or implementation authority.
- Do not move legacy prose into PRD Builder or Planning Wizard owner docs.
owner_hints:
- Plans/Plan_Document_System.md
- Plans/00-plans-index.md
- Plans/prd_planning_runtime_contracts.json
```

## Ledger Compile Addendum - pldg-20260703-001-feature-intake

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260703-001-feature-intake` into this owner doc. The ledger remains source/planning memory; these PlanUnits are the live canonical evidence. This compile does not create WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or a governance seal.

### PDS-018 - PDS-018

```yaml
plan_unit_id: PDS-018
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: >-
  The import preserves raw target_docs exactly, but future compile must adjudicate 12 empty target-doc rows, pathless aliases, missing placeholders such as Terminal_Integration.md / Context_Management.md / Skill_System.md, process-governance placeholders, and conditional owner docs before writing canonical Plans.
gui_related: false
gui_classification_reason: Backend/orchestration import guardrail; not itself GUI implementation work.
depends_on:
- PDS-003
- PNC-001
unblocks: []
acceptance_criteria:
- atom-0122 source details remain traceable through source_lineage and preserved source fields.
- No WorkNodes, NodeSeeds, executable queues, implementation files, production build tasks, generated governance artifacts, or governance seal outputs are created by this compile.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260703-001-feature-intake
risk_class: import_guardrail_compile
reasoning_tier: high
context_scope: import_guardrail
implementation_surfaces:
- Plans/Plan_Document_System.md
node_compile_hint:
  mode: atom_0122
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260703-001-feature-intake:atom-0122
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/records/design_atoms.jsonl:atom-0122
- subagent:019f297e-fc1f-7e70-a9ab-ddd11d446df3
- subagent:019f297e-fcd6-71f1-a6f2-e410e13a3c38
source_atom_ids:
- atom-0122
owner_hints:
- Plans/ledgers/v2/pldg-20260703-001-feature-intake/source_shards/external_repo_import_20260703/parallel_agent_synthesis_20260703.json
preserved_exact_tokens:
- 12 rows have empty target_docs
- Terminal_Integration.md
- Context_Management.md
- Skill_System.md
- Spec_Lock / governance seal docs
- Future compile must adjudicate missing and stale target docs
negative_constraints: []
compile_disposition: create_new_planunit
```

## Implementation Readiness Gate Addendum - 2026-07-05

This addendum owns the implementation-readiness blocker registry shape. It does not create WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, generated governance seal artifacts, or production build tasks.

### PDS-019 - Implementation Readiness Blocker Registry

```yaml
plan_unit_id: PDS-019
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: >-
  Plans/.implementation_readiness/readiness_blockers.jsonl is the file-backed implementation-readiness blocker
  registry. Each row uses schema_id `pm.implementation_readiness.blocker.v1` and records blocker_id,
  blocker_family, status, severity, summary, exact owner_docs, blocked_surfaces, blocked_false_proofs,
  required_evidence, acceptance_to_close, source_refs, and notes. The required blocker families are
  contract_materialization, persistence_materialization, gui_wiring, security_boundary, runtime_lifecycle,
  provider_stream, behavioral_acceptance, structural_integrity, owner_routing, currentness, and
  clean_room_harness. Plans/.implementation_readiness/readiness_matrix.json owns the blocker schema,
  false-proof guardrails, proof dimensions, and Wizard gate contract; buildability_gate_report.json is the
  generated consumer report. Open blocker rows disable Approve And Build; closed or accepted_risk rows remain
  historical closure evidence and do not require disabled reasons. readiness_blockers.jsonl and readiness_matrix.json
  are governed readiness inputs, buildability_gate_report.json is a generated governed report, and
  scripts/pm-implementation-readiness.py is the governed validator/generator registered through Spec Lock during
  governance seal. Passing plan validators, source-preservation acceptance, existing schemas, wiring JSON existence,
  and semantic closure are explicitly insufficient to close a blocker without scope-matched concrete evidence. PDS-020
  owns the narrower non-executable spec/schema/validator/fixture closure lane for non-runtime families; ordinary
  buildability still requires command-wiring, security, persistence, currentness, provider, structural, owner-routing,
  and clean-room lifecycle evidence at the scope named by each blocker row. Partial
  PNC-019 bootstrap-authority evidence may be recorded while runtime_lifecycle and clean_room_harness blockers remain
  open; it must not be counted as blocker closure or ordinary product buildability.
gui_related: false
gui_classification_reason: Defines registry schema and governance artifacts rather than visual presentation.
depends_on: [PDS-016, PNC-019]
unblocks: [PWIZ-018, PG-060]
acceptance_criteria:
  - The registry contains all required blocker families and exact owner_docs for each open blocker.
  - The readiness matrix records the blocker schema and false-proof guardrails.
  - The buildability gate report is generated from the registry and matrix rather than hand-authored as product truth.
  - Closed and accepted_risk rows remain allowed historical evidence and are excluded from open disabled-reason projection.
  - The readiness script, registry, matrix, and generated report have documented governance status and Spec Lock registration policy.
  - Preservation-only acceptance criteria and validator success cannot close implementation-readiness blockers.
  - PNC-019 bootstrap-authority evidence can be partial/blocked evidence only; it does not close runtime_lifecycle or clean_room_harness without executable lifecycle proof.
validation_surfaces:
  - python3 scripts/pm-implementation-readiness.py validate
  - python3 scripts/pm-implementation-readiness.py self-test
  - python3 scripts/pm-plans-verify.py validate-implementation-readiness
  - python3 scripts/pm-plan-index.py validate
risk_class: false_implementation_readiness_registry
reasoning_tier: high
context_scope: implementation_readiness_registry
implementation_surfaces:
  - Plans/Plan_Document_System.md
  - Plans/.implementation_readiness/readiness_blockers.jsonl
  - Plans/.implementation_readiness/readiness_matrix.json
  - Plans/.implementation_readiness/buildability_gate_report.json
  - scripts/pm-implementation-readiness.py
node_compile_hint:
  mode: implementation_readiness_registry
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - source_ref:chat:2026-07-05-implementation-readiness-buildability-gate
  - Plans/Planning_Wizard.md#PWIZ-018
  - Plans/Plan_To_Node_Compilation.md#PNC-019
  - Plans/Plan_To_Node_Compilation.md#PNC-022
preserved_exact_tokens:
  - "readiness_blockers.jsonl"
  - "readiness_matrix.json"
  - "buildability_gate_report.json"
  - "contract_materialization"
  - "persistence_materialization"
  - "gui_wiring"
  - "security_boundary"
  - "runtime_lifecycle"
  - "provider_stream"
  - "behavioral_acceptance"
  - "structural_integrity"
  - "owner_routing"
  - "currentness"
  - "clean_room_harness"
negative_constraints:
  - Do not treat existing JSON schema presence as enough.
  - Do not treat validators passing as enough.
  - Do not treat preservation-only acceptance criteria as behavioral acceptance.
  - Do not create product WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, or production build tasks from the registry.
owner_hints:
  - Plans/Plan_Document_System.md
  - Plans/Planning_Wizard.md
  - Plans/Plan_To_Node_Compilation.md
  - Plans/Progression_Gates.md
```

### PDS-020 - Non-Executable Readiness Closure Evidence Registry

```yaml
plan_unit_id: PDS-020
unit_type: schema_contract
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: >-
  Plans/.implementation_readiness/non_executable_closure_evidence.schema.json owns the shape of the non-executable
  implementation-readiness closure evidence artifact, and Plans/.implementation_readiness/non_executable_closure_evidence.json
  records the current closure evidence for blocker families that can be proven from owner-routed specs, schemas,
  validators, and positive/negative fixture contracts before executable PNC-019 certification. This closure lane may
  close contract_materialization, persistence_materialization, provider_stream, security_boundary, gui_wiring,
  behavioral_acceptance, structural_integrity, owner_routing, and currentness only at
  closure_scope=non_executable_spec_schema_validator_fixture_only. It must leave runtime_lifecycle and
  clean_room_harness open until executable lifecycle and clean-room harness receipts exist. The evidence file records
  zero forbidden artifacts for WorkNodes, NodeSeeds, candidates, queues, manifests, implementation files, runtime
  launches, and production build tasks, and scripts/pm-implementation-readiness.py validates the closed-family set,
  remaining-family set, storage registry Draft 2020-12 validation, provider stream owner split, persistence/security
  fixtures, GUI disabled-state binding, behavioral-acceptance rejection of preservation-only proof, structural
  integrity, owner routing, currentness, Spec Lock registration, and buildability_gate_passed=false.
gui_related: false
gui_classification_reason: Defines readiness evidence governance and validation behavior, not visual presentation.
depends_on: [PDS-019, PNC-019, PNC-021, PNC-022]
unblocks: [PG-060, PWIZ-018]
acceptance_criteria:
  - The evidence JSON validates against Plans/.implementation_readiness/non_executable_closure_evidence.schema.json.
  - Closed non-executable blocker rows carry closure_evidence_refs pointing to the evidence artifact.
  - runtime_lifecycle and clean_room_harness remain open unless executable PNC-019 lifecycle and clean-room receipts exist.
  - buildability_gate_passed remains false while PNC-019 hard-disabled evidence remains present.
  - The evidence artifact and schema are registered in Spec Lock during governance seal.
  - The closure lane does not create WorkNodes, NodeSeeds, candidates, queues, manifests, implementation files, runtime launches, or production build tasks.
validation_surfaces:
  - python3 scripts/pm-implementation-readiness.py validate
  - python3 scripts/pm-implementation-readiness.py self-test
  - python3 scripts/pm-plans-verify.py validate-implementation-readiness
  - python3 scripts/pm-plan-index.py validate
risk_class: false_non_executable_closure_overclaim
reasoning_tier: high
context_scope: non_executable_implementation_readiness_closure
implementation_surfaces:
  - Plans/Plan_Document_System.md
  - Plans/.implementation_readiness/non_executable_closure_evidence.schema.json
  - Plans/.implementation_readiness/non_executable_closure_evidence.json
  - Plans/.implementation_readiness/readiness_blockers.jsonl
  - Plans/.implementation_readiness/readiness_matrix.json
  - Plans/.implementation_readiness/buildability_gate_report.json
  - scripts/pm-implementation-readiness.py
node_compile_hint:
  mode: non_executable_readiness_closure_registry
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - source_ref:chat:2026-07-06-non-executable-readiness-closure
preserved_exact_tokens:
  - "non_executable_spec_schema_validator_fixture_only"
  - "contract_materialization"
  - "persistence_materialization"
  - "provider_stream"
  - "security_boundary"
  - "gui_wiring"
  - "behavioral_acceptance"
  - "structural_integrity"
  - "owner_routing"
  - "currentness"
  - "runtime_lifecycle"
  - "clean_room_harness"
  - "buildability_gate_passed"
  - "PNC-019"
negative_constraints:
  - Do not use non-executable closure evidence as executable lifecycle certification.
  - Do not close runtime_lifecycle or clean_room_harness from static specs, schemas, validators, or fixture definitions.
  - Do not declare Puppet Master buildable while PNC-019 remains hard-disabled.
  - Do not create WorkNodes, NodeSeeds, candidates, queues, manifests, implementation files, runtime launches, or production build tasks from this closure evidence.
owner_hints:
  - Plans/Plan_Document_System.md
  - Plans/.implementation_readiness/non_executable_closure_evidence.json
  - scripts/pm-implementation-readiness.py
```

<!-- FABLE_REMAINING_ACTION_PLAN_REPAIR_20260708_BEGIN -->
## FABLE Remaining Action Plan Repair Notes (2026-07-08)

This owner note closes or dispositions non-runtime rows from `Plans/.audits/fable-20260706/fable_remaining_action_plan.jsonl` that route to this file. It is product prose/spec hygiene only: it creates no WorkNodes, NodeSeeds, queues, runtime artifacts, implementation files, production build tasks, final manifests, or PNC-019 receipts, and it does not mark `buildability_gate_passed` true.

- `registry_line 19` (repaired; source line None; `sfk-7fa2fb61bfa5e1303b9781fd`): PlanUnit quality boundary repaired: behavioral acceptance is required for P0, implementation-readiness, GUI/runtime/user-visible, security, persistence, provider, and build-order-critical PlanUnits; preservation-only acceptance is allowed only for legacy/source-lineage coverage and cannot count as buildability proof; empty unblocks is valid when no downstream dependency is known. Source summary: FABLE P1 #13: replace boilerplate acceptance criteria with behavioral ACs for gui_related/P0 units, populate depends_on/unblocks, execute split_recommended cleanup, and repair corrupted tokens.
- `registry_line 357` (repaired; source line 1197; `sfk-81012510e15c7194687bb33c`): Plan index runtime consumption repaired: Plans/.plan_index/* is authoring/governance/readiness input, not raw shipped runtime authority; shipped Rust/Slint may consume packaged/imported metadata only through an explicit product contract. Source summary: - [HIGH] whole doc: never states whether `Plans/.plan_index/*` artifacts are consumed by the shipped Rust/Slint app at runtime, or are purely authoring-time tooling discarded before build the single biggest ambiguity in this bundle.
- `registry_line 358` (repaired; source line 1198; `sfk-d062076ff34ca358d84be28b`): GUI model routing setting repaired: default is gui_related_model_routing.enabled=false with gui_model_id unset; Settings > Models/Agent Config owns the visible control. Source summary: - [HIGH] L299-337 (PDS-007): the one unambiguously runtime-facing setting ("use different model for GUI elements?") has no UI location, default, or model list hedges with "such as."

<!-- FABLE_REMAINING_ACTION_PLAN_REPAIR_20260708_END -->

## 4. Scoped Assistant Deep Plan PlanUnit Profile

This document gains a third PlanUnit profile alongside the Legacy Converted Plan Profile and the New Plan Authoring Profile: the **Scoped Assistant Deep Plan PlanUnit Profile**. It defines how a Deep Plan (`Thorough`, `Exhaustive`, `BrainStorm`) materializes PlanUnits on Build approval without those units becoming canonical repository PlanUnits.

Scoped units use the standard PlanUnit field set and the standard block grammar defined by PDS-003 and PDS-008, and they pass the same structural validation. A scoped unit may carry dependencies, acceptance conditions, negative constraints, source and research lineage, affected surfaces, risks, expected outcomes, validation tasks, and parallelization hints. Nothing in the field meanings changes; only the scope changes.

Every scoped unit carries explicit scope and parent identity so it can never be mistaken for a global product PlanUnit. It declares `scope_kind: assistant_deep_plan` and names its parent `assistant_plan_id`, `plan_version`, and `plan_hash`. Units are delivered as one `AssistantDeepPlanUnitBundle` (`pm.assistant_plan.planunit_bundle.v1`) that binds `bundle_id`, the parent Plan identity triple, `scope_kind`, the unit list, the source ledger ref, `generated_at`, `validation_status` in `pass|failed`, and validation refs. The bundle is the atomic materialization boundary: a failed bundle admits no units and blocks the Build transition rather than admitting a partial set.

The scoped profile is distinct from canonical repository PlanUnits in authority, not just in labeling. Scoped units are not canonical repository PlanUnits, do not belong to any `owner_doc` under `Plans/**`, do not imply that an owner document exists or must be created, and are never admitted into the global product PlanUnit index. Materializing a bundle performs no write to `Plans/**`, `Plans/_shards/**`, `Plans/.plan_index/**`, `Plans/.evidence/**`, or `Plans/Spec_Lock.json`, refreshes no generated governance, and emits no seal, coverage, or readiness receipt. The `owner_doc` field of a scoped unit names the Assistant Plan identity scope rather than a repository owner document, and the generated PlanUnit index boundary of PDS-006 continues to see only canonical repository units. Index tooling that encounters a scoped bundle must ignore it or reject it explicitly; it must never silently absorb it.

Scoped units map to To-Dos rather than to nodes. On Build approval the Deep Plan first materializes and validates the bundle, then maps units and Plan steps onto the thread To-Do hierarchy owned by `Plans/ToDo_Runtime.md`. A unit may map to several To-Dos and a To-Do may aggregate several tightly related operations, but a raw scoped PlanUnit is never rendered to the user as a To-Do. Scoped units create no NodeSeeds and no WorkNodes; `Plans/Plan_To_Node_Compilation.md` states the matching negative boundary.

Promotion or translation of scoped units into Planning Wizard work or into canonical repository PlanUnits happens only through an explicit user-initiated handoff. `Send To Planning Wizard` may carry the bundle, its parent Plan identity and hash, and its source ledger ref into `Plans/Planning_Wizard.md`, which then performs its own topic conversion, audits, and Final Plan Pack work under its own authority and produces canonical units only through its own approval path. There is no implicit path by which a scoped unit becomes a canonical unit, and no Assistant surface may write canonical PlanUnits directly.

A regular Assistant Plan (`Quick`, `Standard`, `Thorough`) produces no PlanUnits of any kind, scoped or canonical. A request to materialize a bundle for a regular Plan is rejected as an owner-boundary violation.

ContractRef: ContractName:Plans/Assistant_Plan_Runtime.md, ContractName:Plans/Planning_Ledger_System.md, ContractName:Plans/ToDo_Runtime.md, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Planning_Wizard.md

### PDS-021 - Scoped Assistant Deep Plan PlanUnit Profile

```yaml
plan_unit_id: PDS-021
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: >-
  Plan Document System owns a Scoped Assistant Deep Plan PlanUnit Profile in which Deep Plan Build
  approval materializes standard-schema PlanUnits that declare scope_kind assistant_deep_plan and carry
  parent assistant_plan_id, plan_version, and plan_hash inside one AssistantDeepPlanUnitBundle with a pass
  or failed validation status. Scoped units use the standard field set, block grammar, and structural
  validation but are not canonical repository PlanUnits: they belong to no Plans owner document, imply no
  owner document, are never admitted into the generated global PlanUnit index, and their materialization
  writes nothing to Plans product canon, shards, plan index, evidence, or Spec Lock. A failed bundle
  admits no units and blocks Build rather than admitting a partial set, and a regular Plan Quick,
  Standard, or Thorough materializes no PlanUnits at all. PDS-023 explicitly permits app ownership and
  distinguishes the assistant_deep_plan artifact-profile discriminator from EventRecord
  application/project scope. No absent Project rejection may turn an app bundle into global product canon.
gui_related: false
gui_classification_reason: Scoped unit schema, scope declaration, and index exclusion are backend document-standard semantics; the Assistant exposes only hidden details and a To-Do projection owned elsewhere.
depends_on:
  - PDS-001
  - PDS-003
  - PDS-006
  - PDS-008
unblocks: []
acceptance_criteria:
  - Every scoped unit validates against the standard PlanUnit required-field set and declares scope_kind assistant_deep_plan with a complete parent identity triple.
  - A bundle with validation_status failed admits zero units and blocks the Build transition.
  - Index generation over live Plans docs produces the same canonical unit set whether or not scoped bundles exist.
  - Materializing a bundle performs no write to Plans/**, Plans/_shards, Plans/.plan_index, Plans/.evidence, or Plans/Spec_Lock.json.
  - A materialization request for a regular Plan strategy is rejected as an owner-boundary violation.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: scoped_planunit_admitted_as_product_canon
reasoning_tier: high
context_scope: scoped_assistant_planunit_profile
implementation_surfaces:
  - Plans/Plan_Document_System.md
  - Plans/Assistant_Plan_Runtime.md
node_compile_hint:
  mode: scoped_planunit_profile_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "pm-assistant-implementation-2026-09-02-recovered:DPLAN-005"
  - "pm-assistant-implementation-2026-09-02-recovered:DPLAN-006"
  - "pm-assistant-implementation-2026-09-02-recovered:DPLAN-007"
  - "packet:02_RUNTIME_AND_STORAGE_CONTRACTS.md#5.5"
  - "packet:07_DRY_OWNERSHIP_MAP.md#1"
  - "projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#lane-c"
  - "projects-refresh-20261030/pass2/NOPROJECT-PROPOSAL.md#approved-2026-11-03"
  - "Jared, 2026-11-03: Plan mode and scheduled tasks are also available in no project. It's only planning wizard/prd builder/orchestrator that isn't."
preserved_exact_tokens:
  - "scope_kind=assistant_deep_plan"
  - "AssistantDeepPlanUnitBundle"
  - "pm.assistant_plan.planunit_bundle.v1"
negative_constraints:
  - Do not admit scoped units into the global product PlanUnit index.
  - Do not infer or create an owner document from a scoped unit.
  - Do not refresh generated governance from an Assistant Plan build.
owner_hints:
  - Plans/Plan_Document_System.md
  - Plans/Assistant_Plan_Runtime.md
```

### PDS-022 - Scoped Unit To-Do Mapping And Explicit Promotion Only

```yaml
plan_unit_id: PDS-022
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: >-
  Scoped Assistant Deep Plan PlanUnits map onto the thread To-Do hierarchy owned by ToDo Runtime and never onto NodeSeeds or WorkNodes; one unit may produce several To-Dos and one To-Do may aggregate several related operations, but a raw scoped unit is never rendered to the user as a To-Do. Translation of scoped units into Planning Wizard work or into canonical repository PlanUnits occurs only through the explicit user-initiated Send To Planning Wizard handoff, which carries the bundle, parent Plan identity and hash, and source ledger ref and leaves Planning Wizard to produce canonical units through its own approval path. No Assistant surface writes canonical PlanUnits directly and no implicit path converts a scoped unit into a canonical one.
gui_related: true
gui_classification_reason: Determines what the To-Do panel and Plan hidden details may display and forbids exposing raw scoped units as user-visible To-Do rows.
depends_on:
  - PDS-021
unblocks: []
acceptance_criteria:
  - Build maps a validated bundle to To-Dos and creates zero NodeSeeds and zero WorkNodes.
  - No user-visible To-Do row is a raw scoped PlanUnit identifier or body.
  - Canonical PlanUnits appear only after an explicit Planning Wizard approval, never as a side effect of Assistant Build.
  - A handoff payload preserves bundle identity, parent plan identity and hash, and source ledger ref.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: scoped_unit_to_canonical_leak
reasoning_tier: high
context_scope: scoped_unit_mapping_and_promotion
implementation_surfaces:
  - Plans/Plan_Document_System.md
  - Plans/ToDo_Runtime.md
  - Plans/Planning_Wizard.md
node_compile_hint:
  mode: scoped_unit_mapping_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:DPLAN-005
  - pm-assistant-implementation-2026-09-02-recovered:DPLAN-008
  - pm-assistant-implementation-2026-09-02-recovered:PLAN-013
  - "packet:07_DRY_OWNERSHIP_MAP.md#4"
preserved_exact_tokens:
  - "Send To Planning Wizard"
  - "scope_kind=assistant_deep_plan"
negative_constraints:
  - Do not show raw PlanUnits as To-Dos.
  - Do not create canonical PlanUnits from an Assistant Build.
  - Do not compile scoped units into NodeSeeds or WorkNodes.
owner_hints:
  - Plans/Plan_Document_System.md
  - Plans/ToDo_Runtime.md
  - Plans/Planning_Wizard.md
```

### PDS-023 - Application Deep Plan Scoped Bundle Boundary

```yaml
plan_unit_id: PDS-023
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_Document_System.md
canonical_text: AssistantDeepPlanUnitBundle may be owned by a real app thread/Computer with project_id=null, exact
  assistant_plan_id/plan_version/plan_hash and standard structural validation. The profile discriminator scope_kind=assistant_deep_plan
  is separate from EventRecord scope_kind=application and storage scope_partition=app; a single object never uses
  one field for both meanings. Build admission materializes the whole valid scoped bundle and maps units to To-Dos;
  a failed bundle blocks Build atomically and regular Plan materializes none. Scoped units belong to no product
  owner_doc and enter no global PlanUnit index. Plan_To_Node_Compilation consumes them only as an explicitly excluded
  Assistant profile, never NodeSeeds/WorkNodes or an unbound product compile. N25 keeps the source bundle and revision/hash
  bytes immutable and carries an exact linked destination map, not copied product authority. App bundle/ledger/Plan
  custody has counterpart retention/holds/backup and no hidden unlimited bucket.
gui_related: false
gui_classification_reason: Defines identity, custody, admission or compiler boundaries; visual placement is consumed
  from GUI owners.
depends_on:
- PDS-021
- AI-069
unblocks: []
acceptance_criteria:
- App bundle validates without a Project sentinel; artifact profile and execution scope cannot be confused.
- Failed bundle creates no partial To-Dos or units; regular Plan has no bundle.
- Compiler accepts the Assistant-profile distinction while refusing product compilation and global-index admission.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-assistant-contract-check.py
- scripts/pm-plan-index.py
risk_class: scope_authority_and_custody
reasoning_tier: high
context_scope: application_and_project_workflows
implementation_surfaces:
- Plans/Plan_Document_System.md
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
- AssistantDeepPlanUnitBundle
- project_id=null
- scope_kind=assistant_deep_plan
- scope_kind=application
- scope_partition=app
- N25
negative_constraints:
- Do not create owner docs, WorkNodes, NodeSeeds, a global index, governance evidence or Orchestrator activation.
owner_hints:
- Plans/Plan_Document_System.md
```

ContractRef: ContractName:Plans/Plan_Document_System.md#PDS-023, ContractName:Plans/Contracts_V0.md, ContractName:Plans/Permissions_System.md, ContractName:Plans/storage-plan.md
