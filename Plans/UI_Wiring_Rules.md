# UI Wiring Rules (Canonical)


> **Compliance:** This document follows `Plans/DRY_Rules.md` and references SSOT contracts in `Plans/Contracts_V0.md`. Naming: “Puppet Master” only. No open questions; deterministic defaults per `Plans/Decision_Policy.md`.


<!--
PUPPET MASTER -- UI WIRING RULES

ABSOLUTE NAMING RULE:
- Platform name is "Puppet Master" only.
- If older naming exists, refer to it only as "legacy naming" (do not quote it).
-->

<a id="section-0"></a>
## 0. Scope
This file is the canonical SSOT for UI wiring rules that guarantee the Puppet Master GUI is fully wired to backend behavior.
All rules in this document are autonomously verifiable without paid UI tooling; verification relies exclusively on schema validation, deterministic lints, and scriptable checks.

ContractRef: Primitive:UICommand, ContractName:Plans/Contracts_V0.md#7-uicommand, Primitive:Gate

### 0.1 GUI concept reconciliation input

When a GUI concept artifact is included in a reconciliation packet, `Concepts/PMConcept7.html` is the PM7 look-and-behavior reference for wiring review and `Concepts/ChatGuiUpdates2.md` remains historical change lineage. The concept is never an authored owner; artifact hashes and verdicts remain audit-owned. As of 2026-08-12 the artifact carries the direct-manipulation Home movement model (grab handle plus keyboard, no target-picker rail), the repaired resize/collapse/open-in-panel paths, and the contact-aware editor tab silhouette. As of 2026-08-13 it additionally carries the explicit-float-only movement rebuild (window exit is invalid_target, boot never restores floating), adjacent-pair pixel resize with fair-share minimums and the no-dead-space invariant, the top-left corner triangle grip, the dual-surface Reset Layout row in the four-row top-bar Home menu, the single in-canvas chat float system (the base full-screen overlay is retired), all-pane editor tab reorder persistence with the portal-family overflow chip, and the frosted-rail silhouette; the title-bar notification stack sits between the page tabs and the search field again (the 2026-08-12 after-search placement is retired per F3-460). The same-day tweak wave further carries the top-right lines-only grip (the corner triangle is retired), the toggling top-bar Collapse/Expand Bottom Terminal row, the full-height dock_right grid (both retired 2026-10-09 by DL-180: UIW-040 lists Collapse Bottom Terminal as retired with no row, and the chat is a fixed column), target-geometry drop previews with the pickup-band and preview-capture guards, the row-dock cross_basis_px track handle, the progress-driven silhouette redesign extended to the dashboard tab strip, and the retired pane-close glyph. Its app-status-bar removal is superseded on 2026-08-27 by the full-width F3-448 no-bell status bar. Wave 3 (2026-08-13) additionally carries the right-edge vertical-dots kebab below the grip (out of the head rows), two-frame drop-target hysteresis with mid-FLIP hit-test exclusion and the proportional-width placeholder, the live-fitting overflow chip beside the actions cluster with animated tab reorder, the theme-token silhouette skins with the minimap as the only code-pane scrollbar, 2 px vertical workspace padding, and the truth-gated terminal empty state. Wave 4 (2026-08-13) additionally carries latch-based geometric drop targeting (elementsFromPoint retired from resolution), the pointer-capture tab reorder (HTML5 DnD retired), and model-first browser-in-panel deactivation. The path tokens `/PMConcept7.html` and `/ChatGuiUpdates2.md` are evidence lineage, not live Plans owner paths; UI wiring canon remains in this document, GUI product/layout canon remains in `Plans/FinalGUISpec.md`, and command canon remains in `Plans/UI_Command_Catalog.md`. The 2026-08-30 live resize preview successor audit has browser-run and film records. Its audit-level report is absent, so these records establish only their own run or film results. Incomplete or failed rows remain `verification_pending`.

`Concepts/PuppetMasterDashComp.html` and `Concepts/PMConcept.html` are prior concept inputs retained as historical concept lineage when cited by a transfer source; the path tokens `/PuppetMasterDashComp.html` and `/PMConcept.html` remain evidence lineage for reconciliation targeting of their own packets and MUST NOT be copied verbatim into canon or treated as live owner paths.

For the 2026-07-02 GUI/PMConcept readiness repair, `Plans/PMConcept_Control_Reconciliation.json` is the machine-readable concept reconciliation artifact and `Plans/Wiring_Matrix.production.json` is the schema-validated production wiring artifact. PMConcept controls without production command/state/handler/receipt/test coverage remain concept lineage only. PMConcept local/demo/mock data is `concept_fixture_only` unless a canonical owner doc replaces it with a real projected state contract.

Production wiring evidence MUST include accessibility and interaction readiness: every retained actionable control has an accessible name, semantic role, keyboard activation contract, focus behavior, state attributes (`aria-selected`, `aria-expanded`, `aria-checked`, or equivalent native state where applicable), disabled reason projection, UICommand binding, handler target, receipt/event effect, and test evidence. Icon-only controls without names, custom clickable elements without keyboard parity, tab/menu/disclosure controls without state semantics, and disabled controls without user-visible reasons are GATE-010 failures.

Annotation and targeted-revision work is a cross-surface GUI feature, not just a backend `note-schema` tweak. Wiring must cover the reusable GUI components in `Plans/FinalGUISpec.md` (`AnnotationActionMenu`, `AnnotationDrawer`, `ContextChipStrip`), their commands, projected state, status/live-region updates, and separate send-to-chat chip behavior across Assistant Deep Plan, Wizard/PRD review, Interview embedded document pane, and document viewer review surfaces.

Cross-surface wiring reviews for Debug Mode and similar features must verify command IDs, overlays, attachments, and route/open wiring against non-derived owner-doc clusters, including `/runtime/permissions/storage/browser/artifacts/tools/UI`, `/prompt/command`, and `/index/terminology`, while keeping product semantics in the owner docs rather than in wiring rows.

Route-aware wiring verification extends the simple `ui_element_id -> ui_command_id -> handler_location -> expected_event_types` proof with optional metadata fields: `command_arg_contract_ref?`, `route_target_kind?`, `subject_kind?`, `deprecated_alias_for?`, `preconditions?`, `arg_passthrough_requirements?`, `correlation_passthrough?`, and `route_contract?`. Usage route proof is selector-variant aware: event-primary rows require `usage_event`/`usage_event_ref`; a PMConcept7 Ledger attempt row requires `usage_attempt`/`attempt_id` and retains `usage_event_ref` as correlation. Both carry no `OpenSubject` and preserve applicable UsageRecord/runtime/provider/account refs. Current PMConcept7 aggregate provider/account/panel cards are local inspectors and have no route-contract row. These fields are verification hints only; `WiringEntry` consumes route/open semantics and cannot become the route owner.

The wiring layer remains deliberately small: rows key off `ui_command_id`, handler location, expected events, and evidence, while gate logic understands command-normalization metadata and keeps `wiring-schema` expansion minimal instead of duplicating command-owner contracts. The production matrix's single root `response_contract_ref` binds every command row to the CV-333 central v2 response; each row's `result_schema_ref`, where materialized, still names its typed domain result. A shared response declaration does not establish missing typed owner adapters, native handler execution, valid event admission, or end-to-end UI proof.

`GATE-010` route-aware verification includes schema validation, command coverage, handler resolution, `expected-event` emission, unknown-command rejection, architectural lints, wrapper normalization, argument passthrough, correlation passthrough, and route target kind checks.

Runtime action wiring reconciles old `cmd.graph` / `cmd.graph.*` recovery actions to canonical `cmd.runtime` / `cmd.runtime.*` command contracts. Package, lane, and `/package/lane` promotion controls must dispatch through cataloged command IDs rather than ad hoc UI confirms or untyped wiring shortcuts.

Reserved slash-command override policy must resolve into one command-catalog rule: real `cmd.chat`, `cmd.chat.*`, `cmd.orchestrator`, and `cmd.orchestrator.*` IDs must be cataloged before UI wiring lands. Ghost-command validation is derived fresh from current normative `cmd.*` references, current catalog membership, and current production handler/reverse coverage on every check; any referenced-but-uncataloged, multiply registered, or handlerless ID fails closed. This document does not maintain an example list whose status can become stale.

Runtime-artifact wiring consumes `Plans/Runtime_Artifacts_Panel.md` and `/Runtime_Artifacts_Panel.md` for envelope ownership; per-family behavior and bridge-governance semantics are verified by owner references, not by copying runtime-artifact payload rules into wiring rows.

Weak-integration verification tracks dead-end GUI and end-to-end workflow risks when backend `/runtime` or `/governance` behavior exists but is not exposed in the operator control surface. Category labels include `wiring`, `workflow`, `state_contract`, `gui_alignment`, `design_architecture`, `quality`, `evidence_gap`, `corroboration`, `recovery`, `account_usage_pressure`, and `projection_trust`.

Element-centric and command-centric wiring remains the baseline proof: `ui_element_id -> ui_command_id -> handler_location -> expected_event_types` proves dispatch coverage, while route-aware gates add navigation, subject, and `/consumer/runtime-trace` checks without replacing the row shape. The machine-readable wiring schema remains a set of `interactive-element` dispatch rows; producer/consumer trace evidence is layered above that schema rather than used as a substitute for it.

The UI command envelope evidence keeps `command_id`, `issued_at`, `origin`, `correlation_id`, and `args` visible and references `Contracts_V0.md`; wiring rows may verify envelope passthrough but do not redefine the command contract.

A broad public `cmd.nav` / `cmd.nav.*` family is optional alias surface, not the mandatory answer for every route. Wrapper commands can normalize to shared route contracts, and any `cmd.nav` prototype must carry alias `/deprecation`, handler-registration, and gate-maintenance consequences through `GATE-010`.

`GATE-010` must verify that wrapper command IDs normalize to shared route primitives instead of treating every public command ID as independent. Generalized route `/subject` navigation cannot be reduced to one-off handler/event coverage; the gate evidence must prove argument passthrough, subject kind, route target kind, and wrapper normalization.

Stale `Tiers` vocabulary from `FinalGUISpec.md` is compatibility lineage only; wiring rules do not reintroduce `Tiers` as a live route, object, or navigation vocabulary.

Wiring SSOT / SSOTs integrity includes stale or `/degraded` action preconditions, owner-doc `/runtime` gating, dispatcher/runtime gating, and command registration. These are owner-doc blocking issues when they affect action availability; they are not cosmetic drift in wiring prose.

Adjacent `GUI` usage controls such as `auth-mode` and `/effective-account` filtering remain consumer requirements until usage/account owners guarantee them. UI wiring may expose the `/UI` control only when the command and effective-account contract exists.

## Owner / Consumer Map

This document owns UI wiring rules, dispatcher boundary requirements from the UI side, wiring matrix row expectations, and autonomous verification strategy for interactive GUI command coverage. It consumes command identifiers from `Plans/UI_Command_Catalog.md`, command and event envelope contracts from `Plans/Contracts_V0.md`, GUI placement and visible behavior from `Plans/FinalGUISpec.md`, and gate definitions from `Plans/Progression_Gates.md`.

This document does not own product layout, command catalog membership, runtime event schemas, route semantics, storage projections, or evidence bundle schemas. Those remain with their owner docs and are referenced here for wiring verification.

ContractRef: ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Contracts_V0.md, ContractName:Plans/FinalGUISpec.md, ContractName:Plans/Progression_Gates.md

## PlanUnits

### UIW-001 - UI Wiring Scope And Authority

```yaml
plan_unit_id: UIW-001
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: Plans/UI_Wiring_Rules.md is the canonical SSOT for UI wiring rules that prove Puppet Master GUI interactions are wired to backend behavior through typed commands, deterministic lints, schema validation, and scriptable checks.
gui_related: true
gui_classification_reason: The unit governs GUI interaction wiring and user-visible control coverage.
depends_on: []
unblocks: [UIW-002, UIW-003, UIW-004, UIW-006, UIW-007]
acceptance_criteria:
  - UI wiring canon is maintained in this document rather than consumer docs.
  - Verification remains autonomous and does not require paid UI tooling.
  - Product layout, command catalog membership, runtime event schemas, storage projections, and evidence schemas remain with their owner docs.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py lint-contractrefs
  - python3 scripts/pm-plan-migration.py validate --run-dir Plans/.plan_migration/pds-20260611-002-atomize-planunits
risk_class: owner_drift
reasoning_tier: standard
context_scope: ui_wiring
implementation_surfaces: [Plans/UI_Wiring_Rules.md, Plans/Wiring_Matrix.md, Plans/Wiring_Matrix.schema.json]
node_compile_hint: {mode: doc_standardized_planunit, create_worknodes: false}
source_lineage:
  - Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl:UI_Wiring_Rules-S0001
  - Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl:UI_Wiring_Rules-S0002
preserved_exact_tokens: ["Puppet Master", "UI wiring rules", "autonomously verifiable", "schema validation", "deterministic lints", "scriptable checks"]
negative_constraints:
  - Do not make UI wiring the owner for product layout, command catalog membership, runtime event schemas, route semantics, storage projections, or evidence bundle schemas.
owner_hints: [Plans/UI_Wiring_Rules.md]
consumer_docs: [Plans/FinalGUISpec.md, Plans/Wiring_Matrix.md, Plans/UI_Command_Catalog.md]
```

### UIW-002 - Typed UICommand Dispatch Only

```yaml
plan_unit_id: UIW-002
unit_type: constraint
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: The UI layer MUST dispatch only typed UICommand messages with stable command_id values from Plans/UI_Command_Catalog.md. The view layer is a pure function of projected state plus outbound UICommand emissions and MUST NOT call backend services, storage, domain logic, handlers, or services directly.
gui_related: true
gui_classification_reason: The unit constrains GUI/view-layer interaction behavior.
depends_on: [UIW-001]
unblocks: [UIW-004, UIW-007]
acceptance_criteria:
  - User-initiated UI interactions emit typed UICommand envelopes.
  - Backend mutations originate through the dispatcher boundary, not the view layer.
  - Direct UI references to backend services, storage, domain logic, handlers, or services are gate failures.
validation_surfaces:
  - GATE-010 wiring checks
  - UI purity lints
  - Dispatcher tests for unknown-command rejection
risk_class: ui_backend_bypass
reasoning_tier: high
context_scope: ui_dispatch
implementation_surfaces: [Plans/UI_Wiring_Rules.md, Plans/UI_Command_Catalog.md, Plans/Contracts_V0.md]
node_compile_hint: {mode: command_dispatch_constraint, create_worknodes: false}
source_lineage:
  - Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl:UI_Wiring_Rules-S0004
preserved_exact_tokens: ["UICommand", "command_id", "UI Command Dispatcher", "MUST NOT call backend services", "pure function of projected state"]
negative_constraints:
  - The UI MUST NOT call backend services, storage, or domain logic directly.
  - No backend mutation may originate from the view layer.
owner_hints: [Plans/UI_Wiring_Rules.md]
consumer_docs: [Plans/FinalGUISpec.md]
```

### UIW-003 - One Interactive Element Maps To One Command

```yaml
plan_unit_id: UIW-003
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: Every interactive UI element, including buttons, menu items, links, toggles, sliders, and form submits, MUST map to exactly one UICommandID recorded in the Wiring Matrix. Orphan elements and orphan commands are gate failures.
gui_related: true
gui_classification_reason: The unit governs interactive GUI elements and command coverage.
depends_on: [UIW-001]
unblocks: [UIW-006, UIW-007]
acceptance_criteria:
  - Every interactive element has exactly one Wiring Matrix entry.
  - Every UICommandID has a handler registration.
  - Orphan elements and orphan commands fail verification.
validation_surfaces:
  - Plans/Wiring_Matrix.schema.json
  - GATE-010 element-command coverage checks
risk_class: unwired_gui
reasoning_tier: standard
context_scope: ui_elements
implementation_surfaces: [Plans/UI_Wiring_Rules.md, Plans/Wiring_Matrix.md, Plans/UI_Command_Catalog.md]
node_compile_hint: {mode: wiring_coverage_requirement, create_worknodes: false}
source_lineage:
  - Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl:UI_Wiring_Rules-S0005
preserved_exact_tokens: ["one element, one command", "UICommandID", "orphan elements", "orphan commands"]
negative_constraints:
  - No interactive element may exist without a corresponding wiring matrix entry.
  - No UICommandID in Plans/UI_Command_Catalog.md may lack a handler registration.
owner_hints: [Plans/UI_Wiring_Rules.md]
consumer_docs: [Plans/Wiring_Matrix.md, Plans/UI_Command_Catalog.md]
```

### UIW-004 - UI Command Dispatcher Flow

```yaml
plan_unit_id: UIW-004
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: UI command dispatch flows from UI Element to UICommand envelope to Dispatcher to Handler to EventRecord to Projection to UI State. The dispatcher rejects unknown command_id values with structured errors, handlers remain UI-stateless, and UI/view code observes projected state rather than mutating domain state.
gui_related: true
gui_classification_reason: The flow begins and ends at GUI state and constrains user interaction dispatch; backend portions are inseparable from the GUI wiring contract.
split_recommended: false
depends_on: [UIW-002]
unblocks: [UIW-006, UIW-007]
acceptance_criteria:
  - UI command flow preserves command_id, args, and correlation_id through dispatch.
  - Unknown command_id values return structured errors and emit no domain events.
  - Handler modules do not import UI widget/view namespaces or keep UI object references.
validation_surfaces:
  - Dispatcher tests
  - Handler statelessness lint
  - UI purity check
risk_class: dispatcher_integrity
reasoning_tier: high
context_scope: ui_to_runtime_flow
implementation_surfaces: [Plans/UI_Wiring_Rules.md, Plans/Contracts_V0.md]
node_compile_hint: {mode: dispatcher_flow_requirement, create_worknodes: false}
source_lineage:
  - Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl:UI_Wiring_Rules-S0006
  - Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl:UI_Wiring_Rules-S0007
  - Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl:UI_Wiring_Rules-S0008
  - Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl:UI_Wiring_Rules-S0009
preserved_exact_tokens: ["UI Element", "UICommand envelope", "Dispatcher", "Handler", "EventRecord", "Projection", "UI State", "schema_mode", "strict", "/lenient"]
negative_constraints:
  - The UI MUST NOT hold a reference to any handler or service.
  - Browser scenario acceptance rows must not turn UI wiring into the browser product owner.
owner_hints: [Plans/UI_Wiring_Rules.md]
consumer_docs: [Plans/Contracts_V0.md, Plans/FinalGUISpec.md]
```

### UIW-005 - Route-Aware And Cross-Surface Wiring Boundaries

```yaml
plan_unit_id: UIW-005
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: Route-aware and cross-surface wiring verification extends element-to-command proof with metadata such as command_arg_contract_ref, route_target_kind, subject_kind, deprecated_alias_for, preconditions, arg_passthrough_requirements, correlation_passthrough, and route_contract, while keeping route, runtime, product semantics, and GUI layout in their owner docs; cmd.nav.open_usage_subject route-contract rows prove the applicable event-primary usage_event/usage_event_ref or PMConcept7 attempt-primary usage_attempt/attempt_id selector, no OpenSubject, and correlation passthrough, while the pre-existing artifact route/open rows retain their owner-declared OpenSubject bridge and current aggregate cards remain local inspectors.
gui_related: true
gui_classification_reason: The unit governs GUI wiring verification for routed controls, overlays, attachments, and cross-surface interactions.
split_recommended: false
depends_on: [UIW-001, UIW-002]
unblocks: [UIW-006, UIW-007]
acceptance_criteria:
  - Wiring rows may carry route-aware metadata without becoming route owners.
  - Usage drill-through rows carry route_contract proof for the applicable selector and UsageRecord/runtime/provider/account correlation passthrough; cmd.nav.open_usage_subject branches prove absence of OpenSubject, while the pre-existing artifact-wrapper event-primary rows preserve their artifact source-realization bridge and current aggregate cards remain local inspector wiring with no command, receipt, event, or route object id.
  - Concept artifacts are treated as evidence lineage, not live Plans owner paths.
  - Runtime action wiring normalizes stale graph recovery actions to canonical runtime command contracts.
validation_surfaces:
  - GATE-010 route-aware checks
  - ContractRef lint
  - Migration coverage map for retained anchors and aliases
risk_class: route_owner_drift
reasoning_tier: high
context_scope: cross_surface_gui_wiring
implementation_surfaces: [Plans/UI_Wiring_Rules.md, Plans/FinalGUISpec.md, Plans/UI_Command_Catalog.md, Plans/Contracts_V0.md]
node_compile_hint: {mode: route_aware_wiring_metadata, create_worknodes: false}
source_lineage:
  - Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl:UI_Wiring_Rules-S0003
preserved_exact_tokens: ["Concepts/PuppetMasterDashComp.html", "/PuppetMasterDashComp.html", "Concepts/PMConcept.html", "/PMConcept.html", "command_arg_contract_ref", "route_target_kind", "subject_kind", "deprecated_alias_for", "preconditions", "arg_passthrough_requirements", "correlation_passthrough", "route_contract", "GATE-010", "cmd.runtime"]
negative_constraints:
  - Concept artifacts MUST NOT be copied verbatim into canon or treated as live owner paths.
  - WiringEntry consumes route/open semantics and cannot become the route owner.
  - Stale Tiers vocabulary must not be reintroduced as live route, object, or navigation vocabulary.
  - Wiring MUST NOT attach OpenSubject to either cmd.nav.open_usage_subject selector branch, remove the separately owned artifact OpenSubject bridge, or substitute a correlation identity for the object_id required by the chosen selector branch.
owner_hints: [Plans/UI_Wiring_Rules.md]
consumer_docs: [Plans/FinalGUISpec.md, Plans/UI_Command_Catalog.md, Plans/Runtime_Artifacts_Panel.md]
```

### UIW-006 - Wiring Matrix Artifact Contract

```yaml
plan_unit_id: UIW-006
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: The Wiring Matrix binds every interactive UI element to command handler and expected outcome evidence. Rows include ui_element_id, ui_location, ui_command_id, handler_location, expected_event_types, acceptance_checks, and evidence_required, with machine-readable entries keyed by ui_element_id.
gui_related: true
gui_classification_reason: The matrix proves interactive GUI element command coverage.
depends_on: [UIW-003, UIW-004, UIW-005]
unblocks: [UIW-007]
acceptance_criteria:
  - Wiring Matrix JSON stores rows under entries as a map keyed by ui_element_id.
  - Row schema preserves handler, expected event, acceptance, and evidence requirements.
  - Instant Grep and similar wiring addenda point back to owner docs for lifecycle, storage, and runtime canon.
  - >-
    A row whose ui_command_id begins with cmd.forge. must not name a provider (GitHub, GitLab, Azure DevOps,
    Bitbucket) or a provider noun (pull request or pull requests, merge request or merge requests, GitHub
    Actions) in ui_location, acceptance_checks, or evidence_required. A label that varies by provider uses
    the optional vocabulary reference with noun_source, noun_field, and a label_template containing {noun}.
    The selected repository adapter supplies review_noun in provider_matrix_profile.review_vocabulary
    display form, following the automation shell precedent provider_noun_source = selected_automation_binding_adapter
    in Plans/forge_integration_contracts.schema.json#/$defs/automation_shell_projection. Actions & Pipelines
    and the Git remote name Origin are not provider-literal violations.
  - >-
    The vocabulary object is required on every row whose ui_command_id is in the required command set
    [cmd.forge.review.create, cmd.forge.review.merge]; omission fails with wiring_vocabulary_required_missing.
    When pipeline-family rows adopt a provider-varying label, their command IDs join this required set.
  - >-
    The vocabulary binding must pair selected_repository_adapter with review_noun, or
    selected_automation_binding_adapter with pipeline_noun; any other source/field pair fails with
    wiring_vocabulary_binding_mismatch. Render each row by its noun_field: review_noun uses each
    non-null provider_matrix_profile.review_vocabulary in Plans/forge_integration_contract_fixtures.json,
    while pipeline_noun uses pipeline noun display forms. If pipeline display vocabulary is absent from
    the fixtures, report wiring_vocabulary_missing_pipeline_fixtures as a required gap; never substitute
    review nouns. A profile lacking the referenced noun is unsupported.
  - >-
    A selected adapter whose provider_matrix_profile.review_vocabulary is null makes the review action
    unavailable, including generic Git profiles. Skip that profile's label rendering without a validation
    failure and report it as unavailable; never render a blank label.
validation_surfaces:
  - Plans/Wiring_Matrix.schema.json
  - GATE-010 schema validation
  - python3 scripts/pm-plans-verify.py lint-contractrefs
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix enforces the case-insensitive whole-word literal ban, required vocabulary objects, source/field bindings, noun templates, per-noun-field fixture rendering, and null-review-vocabulary unavailability.
risk_class: matrix_schema_drift
reasoning_tier: standard
context_scope: wiring_matrix
implementation_surfaces: [Plans/UI_Wiring_Rules.md, Plans/Wiring_Matrix.md, Plans/Wiring_Matrix.schema.json]
node_compile_hint: {mode: wiring_matrix_artifact_contract, create_worknodes: false}
source_lineage:
  - Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl:UI_Wiring_Rules-S0010
  - Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl:UI_Wiring_Rules-S0011
  - Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl:UI_Wiring_Rules-S0012
  - Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl:UI_Wiring_Rules-S0013
preserved_exact_tokens: ["ui_element_id", "ui_location", "ui_command_id", "handler_location", "expected_event_types", "acceptance_checks", "evidence_required", "entries", "Instant Grep"]
negative_constraints:
  - Wiring rows and reconciliation checks must point back to owner docs for lifecycle, publish/storage, and runtime canon.
owner_hints: [Plans/UI_Wiring_Rules.md]
consumer_docs: [Plans/Wiring_Matrix.md, Plans/Tools.md, Plans/storage-plan.md]
```

### UIW-007 - Autonomous Verification Strategy

```yaml
plan_unit_id: UIW-007
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: UI wiring verification is scriptable and includes schema validation, element uniqueness, command coverage, handler registration, event emission tests, unknown-command rejection tests, handler statelessness lint, UI purity checks, and dead command detection. GATE-010 failures block progression with no manual override.
gui_related: true
gui_classification_reason: The unit verifies GUI controls, command dispatch, and user-visible workflow wiring.
depends_on: [UIW-002, UIW-003, UIW-004, UIW-006]
unblocks: []
acceptance_criteria:
  - Verification runs without paid UI tooling or manual inspection.
  - GATE-010 failures block progression.
  - Ghost-command findings are derived from current normative command references, catalog rows, and production handler/reverse coverage; no hand-maintained example list can override the live result.
  - Evidence bundles produced by checks conform to Plans/evidence.schema.json.
validation_surfaces:
  - GATE-010
  - Plans/evidence.schema.json
  - Future UI wiring verifier scripts
risk_class: false_wiring_completion
reasoning_tier: high
context_scope: ui_wiring_validation
implementation_surfaces: [Plans/UI_Wiring_Rules.md, Plans/Progression_Gates.md, Plans/evidence.schema.json]
node_compile_hint: {mode: verification_strategy, create_worknodes: false}
source_lineage:
  - Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl:UI_Wiring_Rules-S0014
  - Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl:UI_Wiring_Rules-S0015
  - Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl:UI_Wiring_Rules-S0016
preserved_exact_tokens: ["schema validation", "Element uniqueness check", "Coverage check", "Handler registration check", "Event emission test", "Unknown-command rejection test", "Handler statelessness lint", "UI purity check", "Dead command detection", "GATE-010"]
negative_constraints:
  - No manual override is permitted for gate failure.
owner_hints: [Plans/UI_Wiring_Rules.md]
consumer_docs: [Plans/Progression_Gates.md]
```

### UIW-008 - Reference Boundary Preservation

```yaml
plan_unit_id: UIW-008
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: UI wiring references Contracts_V0, UI_Command_Catalog, Architecture_Invariants, Progression_Gates, Wiring_Matrix, Wiring_Matrix.schema.json, evidence.schema.json, DRY_Rules, and Decision_Policy while preserving their owner boundaries.
gui_related: true
gui_classification_reason: The referenced boundaries exist to verify GUI wiring and interactive UI behavior.
depends_on: [UIW-001]
unblocks: []
acceptance_criteria:
  - Reference rows remain exact enough for ContractRef lint and migration coverage.
  - UI wiring does not restate owner-doc contracts beyond what is needed for wiring verification.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py lint-contractrefs
  - Plans/.plan_migration/pds-20260611-001-standardize-plans/anchor_aliases.json
risk_class: reference_drift
reasoning_tier: standard
context_scope: ui_wiring_references
implementation_surfaces: [Plans/UI_Wiring_Rules.md]
node_compile_hint: {mode: reference_boundary, create_worknodes: false}
source_lineage:
  - Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl:UI_Wiring_Rules-S0017
preserved_exact_tokens: ["Plans/Contracts_V0.md", "Plans/UI_Command_Catalog.md", "Plans/Architecture_Invariants.md", "Plans/Progression_Gates.md", "Plans/Wiring_Matrix.md", "Plans/Wiring_Matrix.schema.json", "Plans/evidence.schema.json", "Plans/DRY_Rules.md", "Plans/Decision_Policy.md"]
negative_constraints:
  - Do not convert reference rows into competing owner prose.
owner_hints: [Plans/UI_Wiring_Rules.md]
consumer_docs: []
```

### UIW-009 - Approve And Build Disabled Reason Projection

```yaml
plan_unit_id: UIW-009
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: >-
  The Planning Wizard final-review control for `cmd.planning_wizard.approve_and_build` must derive its enabled state
  from `Plans/.implementation_readiness/buildability_gate_report.json`. When `buildability_gate_passed=false`, the UI
  projection keeps the control disabled and fills `state.planning_wizard.final_review.approve_and_build.disabled_reason`
  from the report's currently open blocker families, blocker IDs, exact owner_docs, and hard disabled reasons that are
  present. The view layer must not infer enablement from Wiring Matrix row existence, command catalog presence, schema
  validation, semantic closure, source preservation, or other validators passing. Disabled controls must not dispatch
  PlanApproved, create or bind PlanCompileRun, or start runtime/build surfaces. PNC-019 bootstrap authority for the
  compiler/harness/certifier path remains a disabled-state reason boundary, not a UI enablement source for ordinary
  product work.
gui_related: true
gui_classification_reason: Defines user-visible Approve And Build disabled state and command-dispatch blocking behavior.
depends_on: [UIW-002, UIW-003, UIW-006, UIW-007, PWIZ-018, PNC-022]
unblocks: [PG-060]
acceptance_criteria:
  - The Approve And Build UI state consumes buildability_gate_report.json.
  - The disabled reason projection lists currently open blocker families, blocker IDs, exact owner_docs, and PNC-019 hard disabled reason only when present.
  - Disabled Approve And Build cannot dispatch PlanApproved or create/bind PlanCompileRun.
  - Bootstrap authority for PNC-019 certification does not enable the control while buildability_gate_passed=false.
  - Wiring Matrix presence and schema validation are not enough to enable the command.
validation_surfaces:
  - python3 scripts/pm-implementation-readiness.py validate
  - python3 scripts/pm-plans-verify.py validate-implementation-readiness
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: disabled_command_false_enablement
reasoning_tier: high
context_scope: approve_and_build_ui_wiring
implementation_surfaces:
  - Plans/UI_Wiring_Rules.md
  - Plans/Planning_Wizard.md
  - Plans/.implementation_readiness/buildability_gate_report.json
  - Plans/Wiring_Matrix.production.json
node_compile_hint:
  mode: approve_and_build_disabled_reason_projection
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - source_ref:chat:2026-07-05-implementation-readiness-buildability-gate
  - Plans/Planning_Wizard.md#PWIZ-018
preserved_exact_tokens:
  - "cmd.planning_wizard.approve_and_build"
  - "disabled_reason"
  - "blocker families"
  - "exact owner_docs"
  - "PNC-019"
negative_constraints:
  - Do not infer Approve And Build enablement from Wiring Matrix row existence, command catalog presence, schema validation, semantic closure, source preservation, or validators passing.
  - Do not let a disabled Approve And Build control emit PlanApproved, create or bind PlanCompileRun, or start runtime/build surfaces.
owner_hints:
  - Plans/UI_Wiring_Rules.md
  - Plans/Planning_Wizard.md
  - Plans/Wiring_Matrix.production.json
```

---

<a id="section-1"></a>
## 1. Rule 1 — UI Command Dispatch Only

The UI layer MUST dispatch only typed `UICommand` messages whose `command_id` values are stable IDs drawn from `Plans/UI_Command_Catalog.md`.

**Hard rules:**
- The UI MUST NOT call backend services, storage, or domain logic directly.
- All user-initiated interactions flow through the UI Command Dispatcher boundary (see [§3](#section-3)).
- No backend mutation may originate from the view layer; the view layer is a pure function of projected state plus outbound `UICommand` emissions.

ContractRef: ContractName:Plans/Contracts_V0.md#7-uicommand, ContractName:Architecture_Invariants.md#INV-004, ContractName:Architecture_Invariants.md#INV-011

---

<a id="section-2"></a>
## 2. Rule 2 — One Element, One Command

Every interactive UI element (button, menu item, link, toggle, slider, form submit) MUST map to exactly one `UICommandID`.

**Hard rules:**
- The mapping is recorded in the Wiring Matrix (`Plans/Wiring_Matrix.md`, validated by `Plans/Wiring_Matrix.schema.json`).
- No interactive element may exist without a corresponding wiring matrix entry.
- No `UICommandID` in `Plans/UI_Command_Catalog.md` may lack a handler registration.
- Orphan elements (interactive elements with no wiring entry) and orphan commands (catalog entries with no handler) are both gate failures.

ContractRef: ContractName:Plans/UI_Command_Catalog.md, ContractName:Architecture_Invariants.md#INV-012

---

<a id="section-3"></a>
## 3. UI Command Dispatcher Boundary

The **UI Command Dispatcher** is the architectural boundary between the UI layer and backend domain logic.

### 3.1 Data flow

1. **UI Element** — user interaction produces a `UICommand` envelope.
2. **UICommand envelope** — contains `command_id` (stable ID from catalog), `args` (typed key-value map), and `correlation_id` (unique per invocation).
3. **Dispatcher** — routes the envelope to the registered handler by `command_id`.
4. **Handler** — executes domain logic; MUST NOT be called directly by the UI.
5. **EventRecord** — handler emits one or more `EventRecord` events (persisted to seglog).
6. **Projection** — event projections update derived state.
7. **UI State** — the view layer observes projected state; never mutates state directly.

### 3.2 Flow diagram

```
UI Element ──► UICommand ──► Dispatcher ──► Handler ──► EventRecord ──► Projection ──► UI State
   │            (envelope)      (route)      (domain)    (persist)       (derive)       (observe)
   └────────────────────────────────────────────────────────────────────────────────────────┘
                                        feedback via projected state
```

### 3.3 Invariants

- The UI MUST NOT hold a reference to any handler or service; it holds only a dispatch channel.
- Handlers MUST be stateless with respect to UI concerns; they receive a command envelope and emit events.
- The dispatcher MUST reject unknown `command_id` values with a structured error (not a silent no-op).
- Webextract wiring rows must preserve the typed extraction controls: `schema` accepts JSON Schema `draft-07`, `schema_mode` is `strict` or `/lenient`, and `actions` plus `prompt` remain explicit command payload fields rather than UI-only hints.
- Browser scenario `/acceptance` matrix rows MUST include `scenario_id`, `session_class`, `preconditions`, `user_or_agent_action`, `expected_visible_behavior`, `expected_artifacts_or_context`, `recovery_expectation`, and `platform_notes` so wiring gates can verify visible behavior, artifact/context output, recovery, and platform variance without turning UI wiring into the browser product owner.

ContractRef: ContractName:Plans/Contracts_V0.md#7-uicommand, ContractName:Contracts_V0.md#EventRecord, ContractName:Architecture_Invariants.md#INV-004

---

<a id="section-4"></a>
## 4. Wiring Matrix Concept


The **Wiring Matrix** is a verification artifact that binds every interactive UI element to its command handler and expected outcomes.

### 4.1 Row schema

Each row maps:

| Field | Description |
|-------|-------------|
| `ui_element_id` | Stable identifier for the interactive element |
| `ui_location` | Screen / panel / section where the element appears |
| `ui_command_id` | Stable `UICommandID` from `Plans/UI_Command_Catalog.md` |
| `handler_location` | Canonical Rust module/function path for the dispatcher target (e.g. `handlers::github_auth::connect` or `crate::core::handlers::auth::connect`) |
| `expected_event_types` | List of `EventRecord` event types the handler MUST emit |
| `acceptance_checks` | Deterministic checks that verify correct behavior |
| `evidence_required` | Artifacts that MUST be produced for gate evidence |

Machine-readable shape:
- The wiring matrix JSON stores rows under `entries` as a map keyed by `ui_element_id`.
- This keying enforces uniqueness of interactive element IDs as part of schema validation.

### 4.2 Artifacts

- **Schema:** `Plans/Wiring_Matrix.schema.json` — JSON Schema that the matrix MUST validate against.
- **Template + examples:** `Plans/Wiring_Matrix.md` — human-readable matrix with inline examples.
- The matrix is both documentation and testable specification; GATE-010 defines the verifier checks.

ContractRef: SchemaID:Wiring_Matrix.schema.json, Gate:GATE-010

### Search Index Acceleration Wiring Addendum

`Plans/Wiring_Matrix.md` / `/Wiring_Matrix.md` keeps consumer wiring edges for Instant Grep current across `grep`, dirty-layer freshness indicators, build-pipeline status, Search panel controls, and command IDs, but it consumes rather than owns product semantics. Wiring rows and `/reconciliation` checks MUST point back to owner docs for lifecycle, `/publish/storage`, and `/runtime` canon: `Plans/Tools.md` owns grep and index-acceleration behavior, `Plans/storage-plan.md` owns dirty-layer storage and snapshot publication, and `Plans/UI_Command_Catalog.md` owns stable command payloads.

---

<a id="section-5"></a>
## 5. Autonomous Verification Strategy

All wiring verification is scriptable and runs without paid UI tooling or manual inspection.

### 5.1 Verification checks

1. **Schema validation** — Wiring matrix JSON validates against `Plans/Wiring_Matrix.schema.json`.
2. **Element uniqueness check** — Every `entries` key is unique and each row's `ui_element_id` matches its key (`one element, one command`).
3. **Coverage check** — Every `UICommandID` in `Plans/UI_Command_Catalog.md` has at least one wiring matrix entry.
4. **Handler registration check** — Every wiring matrix entry's `handler_location` resolves to a real module and function in the Rust source tree, and failures produce a deterministic report containing `ui_element_id`, `ui_command_id`, unresolved `handler_location`, and candidate source files inspected.
5. **Event emission test** — Tests that exercise command dispatch verify the `expected_event_types` listed in the wiring matrix are emitted.
6. **Unknown-command rejection test** — Dispatcher tests verify unrecognized `command_id` values return a structured error object and emit no domain events.
7. **Handler statelessness lint** — Handler modules may depend on command envelopes, domain services, and event types, but MUST NOT import UI widget/view namespaces or keep UI object references.
8. **UI purity check** — UI/view-layer code may dispatch commands and observe projected state, but direct mutation of domain/projected state outside dispatcher/projection/store modules is a gate failure.
9. **Dead command detection** — `UICommandID` values found in source code but absent from `Plans/UI_Command_Catalog.md` are flagged as dead commands.

### 5.2 Execution

- GATE-010 checks are deterministic and scriptable.
- Current automation status is tracked in `Plans/Progression_Gates.md#GATE-010`.
- Gate failure blocks progression; no manual override is permitted.
- Evidence bundles produced by the checks conform to `Plans/evidence.schema.json`.

ContractRef: Gate:GATE-010, ContractName:Progression_Gates.md, SchemaID:evidence.schema.json

---

<a id="section-6"></a>
## 6. References

| Document | Purpose |
|----------|---------|
| `Plans/Contracts_V0.md` | Canonical contracts: `UICommand`, `EventRecord`, `AuthState` |
| `Plans/UI_Command_Catalog.md` | SSOT list of stable `UICommandID` values |
| `Plans/Architecture_Invariants.md` | Cross-cutting invariants (INV-004, INV-011, INV-012) |
| `Plans/Progression_Gates.md` | Gate definitions and verifier role (GATE-010) |
| `Plans/Wiring_Matrix.md` | Wiring matrix template and examples |
| `Plans/Wiring_Matrix.schema.json` | JSON Schema for wiring matrix validation |
| `Plans/evidence.schema.json` | Evidence bundle schema |
| `Plans/DRY_Rules.md` | Anti-drift and SSOT reference rules |
| `Plans/Decision_Policy.md` | Decision escalation and policy rules |

## Migration Coverage

Original pilot hash: `aae0e662365537fbf58be77eb52a9848401db204e7521288c2e2d75375f268f1`.

Run-scoped proof artifacts:
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/original_hashes.json`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/span_map.jsonl`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/coverage_map.jsonl`
- `Plans/.plan_migration/pds-20260611-001-standardize-plans/anchor_aliases.json`

| Original spans | Standardized disposition |
| --- | --- |
| `UI_Wiring_Rules-S0001` - `UI_Wiring_Rules-S0002` | Scope and authority preserved; covered by `UIW-001`. |
| `UI_Wiring_Rules-S0003` | GUI concept lineage, route-aware metadata, stale/retired vocabulary, and owner boundaries preserved; covered by `UIW-005`. |
| `UI_Wiring_Rules-S0004` | Rule 1 hard constraints preserved; covered by `UIW-002`. |
| `UI_Wiring_Rules-S0005` | Rule 2 hard constraints preserved; covered by `UIW-003`. |
| `UI_Wiring_Rules-S0006` - `UI_Wiring_Rules-S0009` | Dispatcher boundary, data flow, diagram, and invariants preserved; covered by `UIW-004`. |
| `UI_Wiring_Rules-S0010` - `UI_Wiring_Rules-S0013` | Wiring Matrix concept, row schema, artifacts, and Instant Grep consumer addendum preserved; covered by `UIW-006`. |
| `UI_Wiring_Rules-S0014` - `UI_Wiring_Rules-S0016` | Autonomous verification strategy and execution requirements preserved; covered by `UIW-007`. |
| `UI_Wiring_Rules-S0017` | Reference table preserved; covered by `UIW-008`. |

No WorkNodes, NodeSeeds, executable build tasks, Spec Lock refresh, shard regeneration, evidence refresh, or plan_graph update was performed during this pilot conversion.

## FABLE Deferred Action Concrete Repair Addendum - 2026-07-08

This addendum repairs non-runtime UI wiring rows without creating WorkNodes, implementation files, runtime artifacts, or PNC-019 evidence.

- Repairs `sfk-58d6d13ed1139428d3f6a692`: `handler_location` grammar is `{crate_root}::{module_path}::{function_name}`. Pre-implementation rows use `handler_status = planned` with `owner_doc_ref`; implementation-ready rows require `handler_status = resolved` and a real module path. Missing handler fallback is `handler_status = missing` and blocks buildability rather than inventing a source path.

## PMConcept7 Home Workspace wiring rules — 2026-08-04

Superseded 2026-10-09 (DL-180): Home is one universal panel system with a fixed chat column. The fixed-zone controls this passage names (Panel 1 through Panel 4, Open Panel and Open Browser in Panel, File Manager's Open in Panel, the host drop targets, Collapse Bottom Terminal and the terminal add and split leaves) are retired; the Home census is UIW-040's closed list, the tab rules are UIW-041 and the wiring rows are `Plans/Wiring_Matrix.md#WM-090`. The rule that every visible control has exactly one production row or a `view_only` disposition, and that preview is local and one semantic end commits once, stands.

Home Workspace is a reconciliation input for UI wiring. Every visible menu item,
grab handle, Browser action, File Manager Open-in-Panel action, drop target, and
semantic resize endpoint has exactly one production wiring row. Preview movement
and resize are local projection updates; only semantic drop/resize end dispatches
the typed command and persists the committed layout once.

Popup/flyout disclosure controls are explicitly view-local and are recorded in the
control census with a `view_only` disposition rather than fabricated command rows.
The compact Home popup's rows are F3-502's (amended 2026-10-09, DL-180: the named and
saved layouts, the chat's rows, Save this layout..., Restore home layout and Run setup
wizard; the earlier four rows Open Panel, Open Browser in Panel, Collapse Bottom
Terminal and Reset Layout, with their Panel 1 through Panel 4 leaves, are retired); each
of its leaves, each tab, "+", panel and tab menu leaf, drop endpoint and committed
divider endpoint resolves to one typed production row and one executable test. Disabled rows project the owner-provided reason and
dispatch zero commands.

Rows must prove the command ID, typed payload, expected layout/terminal revision,
correlation and idempotency values, projected availability, disabled reason,
effect/event or no-persist disposition, explicit invocation path, focus return,
keyboard access, and no unexpected event. The production matrix is the concrete
coverage artifact; this document does not re-own layout or event field schemas.
Home rows cite `Plans/FinalGUISpec.md`, `Plans/FileManager.md`,
`Plans/Section15_MVP_Promoted_Features_Spec.md`, and
`Plans/home_workspace_layout.schema.json` as appropriate.

### UIW-010 - Home Control Census And Semantic Commit Wiring

```yaml
plan_unit_id: UIW-010
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: >-
  Every Home control, submenu leaf, grab handle, drop target, resizer, and disabled state
  is source-hashed and resolves to a selector, state selector, canonical command or
  view-only disposition, event/receipt, handler, production row, and executable test with
  zero omissions. Amended 2026-08-13 - the census additionally covers the top-bar Reset
  Layout row, the Chat and Dashboard Pop Out rows, and the floating bottom-right corner
  resize endpoint. Amended 2026-08-13 (tweak wave) - the grab-handle rows describe the
  top-right lines-only grip (the corner-triangle wording is retired), the drop-target
  rows carry the target-geometry change-gated hover-preview acceptance (the
  pickup-footprint wording is retired), and the census adds the row-dock track-handle
  resize endpoint (home.resizer.dock_track). Amended 2026-10-09 (DL-180): the census
  is UIW-040's closed list of the universal panel controls; the fixed-zone rows named
  above (the Dashboard Pop Out, the floating corner and dock track resizers, the
  grab-handle and host drop-target rows) and the terminal caps are retired, and the
  Chat's Pop Out row is the chat's Pop out into its own window only.
gui_related: true
gui_classification_reason: This unit owns concrete UI-to-command wiring completeness for the Home workspace.
split_recommended: false
depends_on: [UIW-009, F3-501, UCC-144, CV-323]
unblocks: []
acceptance_criteria:
- Disclosure-only menu/flyout actions are view_only; each selected leaf maps to exactly one command and exact result/event family.
- Pointermove and live resize preview have no command/event/persistence mapping; one changed pointer-up/drop has one semantic mapping.
- Disabled terminal cap and Collapse states carry exact accessible reasons and zero dispatch. (Amended 2026-10-09, DL-180 - the terminal caps and Collapse Bottom Terminal are retired; every disabled Home control of UIW-040 carries its owner's reason and zero dispatch.)
- The source-hashed control census reports unresolved_count=0 and every production row names an executable test, not declarative prose alone.
validation_surfaces:
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
- Plans/Automated_Testing_System.md#ATS-075
- Plans/Automated_Testing_System.md#ATS-076
- python3 scripts/pm-plan-index.py validate
risk_class: home_wiring_orphan
reasoning_tier: standard
context_scope: home_control_wiring
implementation_surfaces: [Plans/UI_Wiring_Rules.md, Plans/Wiring_Matrix.production.json, Plans/PMConcept7_Home_Workspace_Control_Reconciliation.json]
node_compile_hint:
  mode: home_control_wiring
  create_worknodes: false
source_lineage:
- PMConcept7_Home_Workspace_Audit_Packet_v1/shared/04_COMMAND_EVENT_STORAGE_WIRING.md
preserved_exact_tokens: [view_only, unresolved_count, pointermove, disabled reason]
negative_constraints:
- Do not count a declarative wiring row as executable test proof.
- Do not fabricate commands for disclosure-only controls.
compatibility_only_notes: []
stale_retired_dispositions:
- The prior non-census Home reconciliation summary is superseded by the source-hashed control census.
- "Amended 2026-10-09 (DL-180): the census contents are UIW-040's closed list; the fixed-zone rows, the terminal caps and Collapse Bottom Terminal leave it. DL-180 is cited here and not in depends_on: DL-180 builds on DL-147, whose chain already reaches this unit, so the dependency would close a loop; UIW-040 depends on this unit instead. Cases written for the retired four-panel Home model do not prove this row; replacement executable cases are owed (ATS-075/076)."
owner_hints: [Plans/UI_Wiring_Rules.md, Plans/Wiring_Matrix.production.json]
```

## PMConcept7 Cozy Shelves Integration Addendum - 2026-07-28

§0.1 update: `Concepts/PMConcept7.html` remains the primary concept input for wiring review, now carrying the integrated Cozy Shelves rail panels (File Manager, Search, Source Control, GitHub Actions, Docker, Testing, Agents, Runtime Artifacts per `Plans/FinalGUISpec.md` F3-497) and the Debug & Run panel with its fleshed bottom Debug tab (Run & Debug Revival, F3-482..F3-495). The historical 2026-07-29 integrated-panel census (CozyShelves_PM7_Control_Reconciliation, dated 2026-07-28 in `Plans/UI_Command_Catalog.md` UCC-143; the file was never committed to Plans/ or kept on the evidence share, so the pointer was removed in the 2026-11-28 spec completeness repair) is not currentness evidence after the PM6/PM7 rebaseline; a true re-census is required before restoring any 100% command-coverage claim. The concept-phase census CozyShelves_Control_Reconciliation of the source-lineage `Concepts/rail-concepts/**` files was never committed to Plans/ or kept on the evidence share, so its pointer was removed in the 2026-11-28 spec completeness repair and its currency at the relocated `QwenRailConcepts/**` paths cannot be checked. Independently of the deferred PM7 census, the catalog and wiring rows retain the named command dispositions: the `cmd.run_debug.*` family is registered in the Run & Debug Revival Addendum and wired in `Plans/Wiring_Matrix.production.json` (rows `catalog.run_debug_*`), and `cmd.chat.open` is recorded as a compatibility alias of `cmd.chat.open_thread` (exclusions-registered, no second primary row). This note creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

§0.1 update 2026-10-09 (`Plans/Decision_Log.md#DL-162`, `#DL-163`): `Concepts/PMConcept7.html` remains the primary concept input for wiring review. Its rail panels and bottom Debug tab now carry the Polish design (`Plans/FinalGUISpec.md` F3-618 to F3-625), shown as a skin over the same shell panels: every shell control keeps its command id and its `data-demo-action` and `data-demo-arg`, and the Jujutsu view's five tabs (F3-623, F3-624) dispatch only existing `cmd.jujutsu.*`, `cmd.forge.review.*`, `cmd.file.open` and `ui.source_control.backup_history.open` ids, so the skin adds no wiring row and changes no census disposition. `Concepts/LeftRailPMConcept7.html` is the comparison copy (concepts A, B, C and "Original", the rail before Polish) and is not a wiring input. This note creates no WorkNodes, NodeSeeds, executable queues, implementation files, runtime artifacts, generated wiring rows, production build tasks, final manifests, or PNC-019 receipts.

Amended 2026-10-09 (`Plans/Decision_Log.md#DL-180`): Home has no bottom zone, so the bottom Debug tab that the two §0.1 updates above name is now the `debug_console` tab kind, opened in any panel and revealed wherever it is by `cmd.run_debug.console.reveal` (`Plans/Commands_System.md#CS-101`). The census of Home controls is `UIW-040`'s.

## Shared Runtime receipt/projection wiring addendum - 2026-08-13

The 26 canonical shared-runtime command IDs owned by `Plans/Commands_System.md` CS-066 and registered by `Plans/UI_Command_Catalog.md` UCC-145 each have one production wiring row. Each row binds the exact sole handler, typed request/result pair, owner state selector, closed disabled-reason set, accessible pending/outcome behavior, and a receipt/projection-only effect. While Event Authority remains `UNKNOWN_OPEN`, every row has `expected_event_types: []`, carries `missing_event_registration`, and proves that no unregistered `EventRecord` is emitted. A command acknowledgement or accepted result is admission only, never terminal domain success.

The compatibility tokens `cmd.lsp.server.restart`, `cmd.lsp.server.diagnose`, `cmd.debug.session.start`, `cmd.debug.session.stop`, `cmd.worktree.provision`, `cmd.worktree.release`, and `cmd.context.receipt.open` have exclusions only; their canonical targets retain their production rows. `cmd.debug.session.action` is rejected and also has no production row. `cmd.remote.reconnect` remains a production wrapper: it resolves an exact `ExecutionEnvironmentId`, calls `cmd.environment.reconnect` through `EnvironmentConnectionCommandRequest`, returns `EnvironmentConnectionCommandResult`, and owns neither a second connection lifecycle nor an event family. The former `remote.reconnect.requested` claim is retired because that family is not registered.

ContractRef: ContractName:Plans/Commands_System.md#CS-066, ContractName:Plans/UI_Command_Catalog.md#UCC-145, ContractName:Plans/Shared_Integration_Runtime.md, ContractName:Plans/DRY_Rules.md#DR-037, SchemaID:pm.shared_runtime.contracts.v1

### UIW-011 - Shared Runtime Production Wiring Without Event Fabrication

```yaml
plan_unit_id: UIW-011
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: >-
  Exactly 26 new shared-runtime commands have production rows with exact handlers,
  typed request and result contracts, projection selectors, closed disabled reasons,
  accessibility and regression evidence, and receipt/projection-only effects carrying
  missing_event_registration until individual Event Authority admission; compatibility
  candidates do not become primary rows, and cmd.remote.reconnect remains an exact-
  environment wrapper over cmd.environment.reconnect.
gui_related: true
gui_classification_reason: This unit owns visible command availability, disabled state, dispatch, progress, outcome, and accessibility wiring.
split_recommended: false
depends_on: [CS-066, UCC-145, DR-037, SIR-004, SIR-005, SIR-008, SIR-010]
unblocks: []
acceptance_criteria:
  - Exactly 26 new canonical command IDs have one production row each and every row binds the CS-066 sole handler, typed request/result, selector, and closed disabled-reason set.
  - Every new row has expected_event_types empty, effect_kind receipt, missing_event_registration evidence, and a test that rejects unexpected persisted events while Event Authority is UNKNOWN_OPEN.
  - Seven compatibility candidate tokens and rejected cmd.debug.session.action have exclusions but no production rows; canonical target commands are not excluded.
  - cmd.remote.reconnect resolves exact ExecutionEnvironmentId and delegates to cmd.environment.reconnect without remote.reconnect.requested or a second lifecycle.
  - Keyboard and pointer activation are identical, focus remains deterministic, and disabled, pending, recovery, and terminal outcomes are announced without secret or raw-output disclosure.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-plan-index.py validate
  - shared-runtime command row census, alias exclusion, exact-handler, receipt/projection, accessibility, restart, race, and no-unregistered-event fixtures
risk_class: shared_runtime_wiring_or_event_authority_drift
reasoning_tier: high
context_scope: shared_runtime_ui_wiring
implementation_surfaces: [Plans/UI_Wiring_Rules.md, Plans/Wiring_Matrix.production.json, Plans/Wiring_Matrix.production.exclusions.json]
node_compile_hint: {mode: shared_runtime_ui_wiring, create_worknodes: false}
source_lineage:
  - PM_Remaining_Runtime_Integration_Final_CORRECTED_2026-08-13/CANDIDATE_COMMAND_ID_REGISTER.json
  - Plans/Shared_Integration_Runtime.md#15.3
preserved_exact_tokens: [missing_event_registration, UNKNOWN_OPEN, cmd.remote.reconnect, cmd.environment.reconnect, ExecutionEnvironmentId, none_pending_event_authority]
negative_constraints:
  - Do not name or emit a new EventRecord family before individual Event Authority admission.
  - Do not register compatibility candidates, the generic debug action, or surface-local command clones as primary production rows.
  - Do not treat accepted dispatch or UI acknowledgement as terminal domain success.
owner_hints: [Plans/UI_Wiring_Rules.md, Plans/Commands_System.md, Plans/UI_Command_Catalog.md, Plans/Shared_Integration_Runtime.md]
```

## PMConcept7 transactional interaction and shared-seat wiring addendum - 2026-08-27

The recovered PMConcept7 direct-manipulation controls use one transactional UI sequence:

1. Snapshot the owner projection and acquire pointer capture or the equivalent keyboard transaction.
2. Render fixed/portal preview geometry, ghost, placeholder, target, and motion state locally; Usage pointer resize advances its real target footprint and repacks only obstructed peers, Usage reorder displaces affected peers, and a dashboard board resizes as the Usage board does (DL-186; amended 2026-10-17, DL-228, it read: Dashboard resize keeps peers frozen); Usage board gravity is not previewed and is applied at settle inside the one commit of step 3 (`Plans/Widget_System.md#WS-019`).
3. Resolve the final pointer/keyboard coordinate and committed semantic target on release.
4. Dispatch exactly one existing command only when the semantic result changed.
5. Reconcile owner result/event/receipt, persist settled state once, then release capture and clear every preview class, portal, placeholder, ghost, pending animation frame, and transient listener.
6. On Escape, `pointercancel`, invalid target, stale revision, or no-change result, restore the snapshot and clean up without a command, receipt, persisted event, or storage write.

Home preset buttons are not a reason to add `cmd.workspace_layout.size_surface`: the UI resolves the
semantic `preset_id` to committed dimensions and dispatches `cmd.workspace_layout.resize_surface`.
Usage room/scope/range/disclosure/filter and popup state remain local projection; explicit refresh,
object-backed Usage/Ledger drill-through, widget commit, Context `Compact Now`, and Context `More Details`
actions use the existing catalog rows. Event-primary callers normalize to usage_event/usage_event_ref; a
PMConcept7 Ledger attempt row normalizes to usage_attempt/attempt_id without `OpenSubject` and retains
usage_event_ref plus provider/account/runtime refs as correlation.
Current PMConcept7 aggregate provider/account/panel cards open local inspectors with no command, receipt, event, or
invented route kind. On the redesigned Usage Accounts room the card body and Details stay local; Use this account
dispatches `cmd.account.select_profile`, and each provider's Auto-switch toggle and switch level at scope provider and each
account's own switch level at scope account (D43, 2026-10-10) commit through the Settings transaction pair
(`Plans/UI_Command_Catalog.md#UCC-147`, `Plans/Settings_System.md#SSYS-044`).
Usage Tidy is one settled layout transaction: steps 3 to 5 run once for the whole repacked room, with exactly one
existing `cmd.widget.move` and one receipt, never one move per card; a Tidy that changes nothing follows step 6.

Amended 2026-10-09 (DL-180): on Home the chat is a fixed column on the right, from the title bar to the status bar
(F3-637); it has no saved Home dock and never moves inside the window. Pop out into its own window (desktop
app) and Dock back are its only move (`cmd.panel.undock` and `cmd.panel.redock` with `chat`), and the same node and
store serve the window. The sentences below keep their identity rules; "saved Home host" now reads as the chat column.

The shared Assistant has one DOM/native component identity and one thread/context store. Shell wiring may
re-seat that same node between its saved Home host and the right-side global host for other primary pages.
`cmd.panel.switch` controls visibility; re-parenting is local shell projection and must preserve node
identity, active thread, draft, transcript, attachments, context state, Context Detail Pane state, and
focus-return target. A second Assistant panel, resize controller, Assistant controller, transcript store, or context
store is a wiring failure.

ContractRef: ContractName:Plans/Commands_System.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Wiring_Matrix.md, ContractName:Plans/DRY_Rules.md, ContractName:Plans/assistant-chat-design.md

### UIW-012 - Transactional Preview Commit Cancel Cleanup And Shared Assistant Re-Seating

```yaml
plan_unit_id: UIW-012
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: >-
  PMConcept7 pointer and keyboard interactions snapshot owner state, project preview
  locally, resolve the final semantic target, dispatch exactly one existing command only
  for a changed commit, reconcile the owner result, persist once, and clear all capture,
  ghost, placeholder, portal, animation-frame, and listener state. Escape, pointercancel,
  invalid, stale, and no-change paths roll back and dispatch nothing. Usage view choices,
  popup state, and current PMConcept7 aggregate provider/account/panel inspectors remain local; event-primary
  callers use usage_event/usage_event_ref, while a PMConcept7 Ledger attempt row dispatches
  cmd.nav.open_usage_subject as a usage_attempt/attempt_id object route without OpenSubject and retains the
  event ref as correlation. Home preset sizing normalizes to resize_surface, and shell
  wiring re-seats one shared Assistant node/store between Home and global hosts without
  cloning or losing thread/context continuity; cmd.panel.switch controls visibility. Amended 2026-10-09 (DL-180): the same
  transaction carries every panel and tab gesture of the universal panels (a tab drag, a
  panel move, a divider, a fold); the chat never moves inside the window, Pop out into its
  own window is its only relocation, and the same node/store serves that window. Usage
  plates carry no magnet (F3-465), so move/resize acquisition is direct on the painted
  controls: a pointerdown on a move or resize control starts the existing controller with
  pointer capture, with no translation attenuation, no acquisition lease, and no
  document-capture handoff. A pointerdown that an intervening overlay or an unrelated
  interactive receives belongs to that target and starts no widget operation. Concurrent
  resize/reorder entry is rejected before mutation; unrelated interactives, cancellation,
  no-op, and settlement cannot leave a latent activation path.
  Usage pointer-resize preview uses the shared target-first slot projection to advance the real placeholder
  footprint and visibly repack only occupied neighbors while retaining peer node identity, paint, DOM order, and
  effect-spy silence. An accepted release commits once: the last-painted topology with only Usage board gravity
  applied at settle inside that one commit (WS-019), so the active card settles where the preview showed it; rollback restores the snapshot. A dashboard board resizes as the Usage board does (DL-186; amended 2026-10-17, DL-228, it read: Dashboard resize retains frozen peers). Usage Tidy runs
  the same commit sequence once for the whole repacked room and dispatches exactly one existing cmd.widget.move with
  one receipt. On the Usage Accounts room the card body and Details stay local, while Use this account, the
  provider Auto-switch toggle and switch level and each account's own switch level dispatch their owner commands
  (UCC-147).
gui_related: true
gui_classification_reason: The unit governs direct manipulation, cleanup, cross-page Assistant seating, and visible state continuity.
split_recommended: false
depends_on: [UIW-010, UIW-011, CS-068, UCC-147, WM-045]
unblocks: [DR-039, ACD-448]
acceptance_criteria:
  - Pointer and keyboard preview state remains local; Usage pointer resize advances the target footprint and visibly repacks only obstructed peers, Usage reorder displaces affected peers, and a dashboard board's resize peers reflow as the Usage board's do (DL-186; amended 2026-10-17, DL-228, from frozen peers). Every preview preserves mounted peer identity, paint, DOM order, and effect-spy silence; Usage move/resize acquisition is direct on the painted controls of plates that carry no magnet (F3-465), with no translation attenuation, acquisition lease, synthetic pointerdown, or second controller; it lets an intervening overlay receive its pointerdown and start no widget operation, excludes unrelated interactive targets, rejects every concurrent operation before mutation, and leaves no latent activation path after any activation or terminal path.
  - A changed pointer release dispatches exactly one canonical command after final-coordinate resolution, a changed keyboard reorder drop dispatches one move command for its selected insertion intent, and each supported keyboard-resize activation settles atomically through one resize command; no-change and cancel paths dispatch nothing. Event-primary Usage callers use usage_event/usage_event_ref, while a PMConcept7 Ledger attempt row uses cmd.nav.open_usage_subject with usage_attempt/attempt_id, retains usage_event_ref plus provider/account/runtime refs as correlation, and carries no OpenSubject. Current aggregate cards remain local with no command, receipt, event, or route identity.
  - Commit and cancel both release capture and remove ghost, placeholder, portal, preview, animation-frame, and transient-listener state.
  - "Usage board gravity is not previewed: the held preview moves only the obstructed peers the first criterion names, the accepted release commits that painted layout with gravity applied at settle inside the same single command, shown cards float up into holes in reading order only after release, and no extra command, receipt, or write follows; Usage Tidy dispatches exactly one cmd.widget.move for the whole repacked room."
  - Home preset sizing uses cmd.workspace_layout.resize_surface after preset resolution and does not register cmd.workspace_layout.size_surface.
  - Re-seating preserves one Assistant node/store, active thread, draft, transcript, attachment, context, detail-pane, and focus identity across primary pages and back to the saved Home dock. (Amended 2026-10-09, DL-180 - the saved Home dock is now the fixed chat column, and the same identity holds across Pop out and Dock back.)
  - "A tab drag, a panel move, a divider drag and a fold each follow this transaction: one changed release dispatches one command and emits one workspace.layout_changed; cancel, no change and failure dispatch nothing (amended 2026-10-09, DL-180)."
  - No WorkNodes, NodeSeeds, executable queues, implementation files, final node manifests, or production build tasks are created.
validation_surfaces:
  - scripts/pm-plans-verify.py
  - scripts/pm-plan-index.py
risk_class: pm7_preview_cleanup_or_shared_assistant_identity_drift
reasoning_tier: high
context_scope: pm7_commands_wiring_dry_assistant
implementation_surfaces:
  - Plans/UI_Wiring_Rules.md
  - Plans/Wiring_Matrix.production.json
  - Plans/assistant-chat-design.md
node_compile_hint:
  mode: pm7_transactional_wiring_and_shared_seat
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - Concepts/pm7-tools/base/PM7-base.html (retired PM7 base; historical source lineage only)
  - Concepts/pm7-tools/build_pm7.py#T33-T43 (retired concept transforms; historical source lineage only)
  - Concepts/pm7-tools/widget_live_resize_preview_source.py (authored T43 Usage-only live resize-preview transform)
  - Concepts/PMConcept7.html (generated artifact; terminal bytes and hash are audit-owned)
  - Plans/.audits/audit-20260829-001-pmconcept7-widget-followup/audit_report.json (current repo-local successor audit status; verdict remains report-owned)
  - "DL-260 source lineage only (no product API or implementation obligation): chatPanel and chatResizer were concept DOM identities; the shared Assistant component, resize ownership and state continuity remain product requirements."
preserved_exact_tokens:
  - pointercancel
  - cmd.workspace_layout.resize_surface
  - cmd.panel.switch
negative_constraints:
  - Do not dispatch or persist pointer-preview frames.
  - Do not leave pointer capture, pending animation frames, portals, ghosts, placeholders, or transient listeners after commit or cancel.
  - Do not give the Usage plates a magnet, an acquisition lease, or a document-capture handoff, or let an occluded pointerdown or one on another interactive start a widget transaction; do not allow two widget-operation controllers to coexist.
  - Do not clone the Assistant node, controller, transcript store, or context store.
  - Do not move, dock or float the chat inside the window; Pop out is its only relocation (DL-180).
  - Do not route aggregate Usage cards, attach OpenSubject to either cmd.nav.open_usage_subject selector branch, or use usage_event_ref as the PMConcept7 Ledger attempt object_id.
stale_retired_dispositions:
  - "Amended 2026-10-09 (DL-180): the chat's saved Home dock and in-window re-seat retire; the transaction covers every panel and tab gesture. DL-180 is cited here and not in depends_on: DL-180 builds on DL-147, whose chain already reaches this unit, so the dependency would close a loop; UIW-041 depends on this unit instead."
owner_hints:
  - Plans/UI_Wiring_Rules.md
  - Plans/Wiring_Matrix.md
  - Plans/assistant-chat-design.md
```

## Typed controls, exact owner routes, and shared hover-overlay addendum - 2026-08-31

Every actionable or focusable control on a touched surface has exactly one canonical command binding or typed local UI action through its real owner. It also exposes current availability, a machine-readable disabled reason when unavailable, one owner/handler destination, and a deterministic result/error/exact return route. A command-required control cannot degrade into page-local mutation. A presentation-only control cannot manufacture a domain command. PMConcept7 controls remain simulation-marked until the native dispatcher and owner handler are observed.

The shared accessible hover overlay owned by FinalGUISpec F3-523 is one consumer of the shared overlay root. It binds actionable/focusable elements, truncated values, technical identifiers, statuses, badges, chart marks, disabled controls, and dynamic pin/unpin state; static body copy and purely decorative nodes are the default exemptions. It preserves the accessible name, supplies stable `aria-describedby` text and `role="tooltip"`, replaces user-facing native `title`, and makes disabled controls keyboard-reachable without allowing activation. Three exemption kinds are documented: a picker plate (`menu`) and a labelled Settings field (`labelled-field`), both in FinalGUISpec F3-523 (amended 2026-10-17, DL-228; it read: one exception), and this one (DL-157, FinalGUISpec F3-590): inside an open assistant-chat activity bar domain preview, which is itself a hover surface, a control opens no hover tag, because the chat shows one hover surface at a time and a tag would replace the preview card under the pointer; such a control names itself by its visible text or accessible name, and a native `title` it carries there is the only tooltip it has. F3-590 lists the controls this covers. `general.interaction.show-tooltips` hides visual paint only; accessibility descriptions remain. Positioning centers above, flips below, clamps to the viewport, never covers a primary action (F3-523, DL-228), and uses the shared overlay root without changing document layout.

ContractRef: ContractName:Plans/FinalGUISpec.md, ContractName:Plans/touch_closure.json, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/Wiring_Matrix.production.json

### UIW-013 - Typed control, owner route, and accessible hover binding

```yaml
plan_unit_id: UIW-013
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: Every touched actionable or focusable control has exactly one canonical command ID or typed local UI action, one availability and disabled-reason contract, one owner route, one tested response and exact return, and a Touch Closure reverse-consumer row. The shared hover overlay owned by FinalGUISpec F3-523 supplies stable aria-describedby descriptions and role=tooltip semantics and theme-native pointer/focus presentation without changing accessible names, enabling disabled actions, dispatching domain work, or changing layout. Native title-only behavior, orphan controls, duplicate keys, missing bindings, inaccessible disabled controls, clipping, stale text, and undocumented exemptions fail the generated census. The documented exemptions remain with F3-523 and F3-590 (DL-157, DL-228); general.interaction.show-tooltips hides visual paint only, retaining accessible descriptions. A control inside an open assistant-chat activity bar domain preview opens no hover tag, since a tag would replace the preview card, and keeps its visible text or accessible name, with a native title where F3-590 lists one; the census counts these as documented exemptions, not missing bindings.
gui_related: true
gui_classification_reason: Defines visible control activation, disabled behavior, hover tags, keyboard access, and exact return.
split_recommended: false
depends_on: [UIW-012, DR-040, F3-523]
unblocks: [WM-046]
acceptance_criteria:
  - Every touched control has exactly one command or typed local action and one owner route or explicit view-only presentation disposition.
  - Guided Tour page/focus presentation uses `ui.guided_tour.focus_route` with `route_target.page_id`; it never dispatches or promotes `cmd.nav.focus_route`.
  - Disabled controls expose a stable reason, remain accessible to focus/description, and cannot activate.
  - Pointer and keyboard-focus hover opening, Escape, 160 ms departure grace, edge flip/clamp, theme changes, glass transparency, Retro 140 ms, standard 240 ms, and reduced-motion immediate behavior are tested.
  - A generated census rejects missing bindings, duplicate keys, stale text, native-title-only behavior, clipping, inaccessible disabled controls, and undocumented exemptions.
  - The census treats the controls inside an open activity bar domain preview that F3-590 lists as documented exemptions (DL-157) and still fails a hover tag on any of them.
  - PMConcept7 remains simulation-only until native dispatcher and handler evidence exists.
validation_surfaces:
  - Plans/FinalGUISpec.md
  - Plans/UI_Wiring_Rules.md
  - scripts/pm-touch-closure-verify.py
risk_class: orphan_control_or_inaccessible_hover_overlay
reasoning_tier: high
context_scope: typed_controls_and_hover_overlay
implementation_surfaces: [Plans/UI_Wiring_Rules.md, Plans/FinalGUISpec.md, Plans/touch_closure.json]
node_compile_hint: {mode: typed_control_and_hover_binding, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Concepts/chat-assistant-concepts/5.6 Pro/PM_Chat_Assistant_5.6_Pro_Standalone.html
  - approved Parallel Canon, Settings, and PMConcept7 Integration Plan
  - "DL-260 source lineage only (no product API or implementation obligation): PMHoverTag/HoverTagController were concept overlay names; F3-523 owns the shared product hover overlay."
  - "DL-260/DL-280 source lineage only (no product DOM or exact-token obligation): data-command-id and data-ui-action-id were concept census instrumentation; product controls bind one canonical command or typed local UI action through the actual owner."
preserved_exact_tokens: [ aria-describedby, role=tooltip, general.interaction.show-tooltips]
negative_constraints:
  - Do not rely on native title as the user-facing tooltip, except for the controls inside an open activity bar domain preview that F3-590 lists (DL-157).
  - Do not enable a disabled control merely to make it focusable.
  - Do not create commands for hover open, close, positioning, or paint.
  - Do not claim native accessibility or Slint runtime proof from browser checks.
owner_hints: [Plans/UI_Wiring_Rules.md, Plans/FinalGUISpec.md, Plans/Wiring_Matrix.md]
```

## Settings command and route-only action wiring addendum - 2026-08-31

Settings wiring has exactly five canonical commands and six specialized route-only UI actions. `Plans/Settings_System.md` owns target, mutation, export, and exact-return semantics; `Plans/Commands_System.md` owns central command-family registration; this document owns the UI action-to-command boundary. A handler-location string is a required sole destination, not evidence that the dispatcher or handler exists. Until native executable evidence observes that path, the action remains unavailable with `handler_unavailable` or another exact Settings-owned disabled reason.

| canonical command | Settings semantic owner | UI action boundary | result/return boundary |
|---|---|---|---|
| `cmd.settings.open` | `Plans/Settings_System.md` SSYS-018/SSYS-019 | Dispatch exactly once for one stable `setting_id` or one `manager_id` plus optional `detail_id`; never route by label, search text, or presentation selector. | `pm.settings_route_request.v1` -> `pm.settings_route_return.v1`; restores the opener only when route, continuation, context, and generations remain current; writes no setting value. |
| `cmd.settings.transaction.preview` | `Plans/Settings_System.md` SSYS-007/SSYS-009/SSYS-018 | Resolve one immutable exact-ID proposal. Preview/cancel is not apply and dispatches no owner mutation. | `pm.settings_transaction_preview_request.v1` -> `pm.settings_transaction_preview.v1`; no write and no domain event. |
| `cmd.settings.transaction.apply` | `Plans/Settings_System.md` SSYS-009/SSYS-018 | Dispatch only from the matching current preview with the exact offered level/key, expected per-setting/owner revisions, preview generation/hash, permission/mode, writer and idempotency identity. | `pm.settings_transaction_apply_request.v1` -> `pm.settings_transaction_result.v1`; terminal UI requires owner readback/receipt, not acknowledgement. |
| `cmd.settings.transaction.rollback` | `Plans/Settings_System.md` SSYS-009/SSYS-018 | Dispatch only for one eligible transaction and rollback token after required confirmation; stale, expired, or already-used recovery dispatches nothing. | `pm.settings_transaction_rollback_request.v1` -> `pm.settings_transaction_result.v1`; failed readback remains failed or recovery-required. |
| `cmd.settings.export` | `Plans/Settings_System.md` SSYS-008/SSYS-018/SSYS-021 | Dispatch one detached exact-ID export under FileSafe/permission policy; credential and protected-session bytes are excluded. | `pm.settings_export_request.v1` -> `pm.settings_export_manifest.v1`; changes no setting value and returns only non-secret artifact/receipt identity. |

| route-only ui_action_id | exact `cmd.settings.open` target | retained owner/action boundary | exact return boundary |
|---|---|---|---|
| `settings.onboarding.open` | `manager_id=onboarding-guided-tour`, `detail_id=overview` | Opens the Settings dependency/entry projection. Product Onboarding remains owned by Planning Wizard/its retained owners; this action starts no onboarding run. | `pm.settings_route_return.v1`; current origin context/focus only. |
| `settings.onboarding.run_again` | `manager_id=onboarding-guided-tour`, `detail_id=run-onboarding-again` | Opens the owner-routed run-again choice. It does not itself restart, reset, or mutate Onboarding. | `pm.settings_route_return.v1`; current origin context/focus only. |
| `settings.guided_tour.resume` | `manager_id=onboarding-guided-tour`, `detail_id=resume-guided-tour` | Opens the retained Guided Tour owner route for its resumable checkpoint (Resume Guided Tour). It does not itself resume, revalidate, or persist tour state; with no checkpoint that can resume it is disabled and dispatches nothing. | `pm.settings_route_return.v1`; current origin context/focus only. |
| `settings.guided_tour.replay` | `manager_id=onboarding-guided-tour`, `detail_id=replay-guided-tour` | Opens the retained Guided Tour owner route. It does not itself replay or persist tour state. | `pm.settings_route_return.v1`; current origin context/focus only. |
| `settings.doctor.open` | `manager_id=doctor`, `detail_id=overview` | Opens the cached/currentness-labelled Doctor projection. Doctor and domain owners retain checks; no probe runs. | `pm.settings_route_return.v1`; current origin context/focus only. |
| `settings.doctor.remediation.open` | `manager_id=doctor`, `detail_id=check:{check_id}` | Opens one exact owner remediation route. It does not execute a probe, repair, permission change, install, or mutation. | `pm.settings_route_return.v1`; current origin context/focus only. |

Each route-only action carries `effect=route_only` and `owner_operation_authorized=false`. All eleven rows require stable role/name, keyboard and pointer parity, current availability and disabled-reason projection, one dispatch at most, deterministic focus return, stale-generation rejection, and a bounded receipt/result assertion with no unexpected persisted EventRecord. A disabled action dispatches zero commands. Concept simulation remains simulation and earns no handler or native-wiring credit.

Under DL-408 (replacing DL-041's naming answer), the DRY default-guard toggle may use the existing preview/apply transaction sequence only after the exact owner-key-to-valid-setting-ID and writer mapping is proven; until then, `owner_contract_missing` disables mutation dispatch and setting writes. `cmd.settings.agent_rules.dry_method_default_guard.set` is retired source lineage and must not have a primary production row, handler or dispatch alias. The sole Settings change event name is `settings.layer.changed`, preserving `app.agent_rules.dry_method_default_guard` and the current result `transaction_id` plus its request/Project/revision/receipt joins. This naming decision does not change current transaction `expected_event_types=[]` until existing owner-adoption prerequisites are satisfied, revive the obsolete per-setting production row, or establish an alias from `settings.agent_rules.dry_method_default_guard.updated`.

ContractRef: ContractName:Plans/Settings_System.md#SSYS-018, ContractName:Plans/Settings_System.md#SSYS-019, ContractName:Plans/Commands_System.md#CS-069, ContractName:Plans/settings_system_contract_fixtures.json, ContractName:Plans/Wiring_Matrix.production.json

### UIW-014 - Complete Settings Command And Route-Only Wiring Family

```yaml
plan_unit_id: UIW-014
unit_type: wiring_contract
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: >-
  The Settings UI exposes exactly five canonical command boundaries and six route-only Onboarding, Guided Tour,
  and Doctor actions. Every row binds one Settings-owned target, one central command, one request/result or exact-return
  contract, one availability/disabled projection, deterministic focus return, and no fabricated owner operation,
  EventRecord, dispatcher, or handler claim.
gui_related: true
gui_classification_reason: The unit governs visible Settings activation, disabled state, route destinations, transaction outcomes, accessibility, and exact focus return.
depends_on: [CS-069, SSYS-018, SSYS-019, SSYS-022, UIW-013]
unblocks: []
acceptance_criteria:
  - The command census is exactly cmd.settings.open, cmd.settings.transaction.preview, cmd.settings.transaction.apply, cmd.settings.transaction.rollback, and cmd.settings.export with their Settings-owned request/result pairs.
  - The route-only census is exactly settings.onboarding.open, settings.onboarding.run_again, settings.guided_tour.resume, settings.guided_tour.replay, settings.doctor.open, and settings.doctor.remediation.open, each dispatching cmd.settings.open with its frozen manager/detail target.
  - All open and specialized route actions return through the one canonical pm.settings_route_return.v1 contract.
  - Route-only actions authorize no Onboarding run, Guided Tour resume or replay, Doctor probe, or remediation operation; disabled actions dispatch nothing.
  - Declared handler destinations, schemas, production-intent rows, and concept simulation do not prove executable handlers or native wiring.
  - Pointer/keyboard parity, accessibility, focus return, stale rejection, exact dispatch count, receipt/result, and no-unregistered-event behavior are required before production credit.
validation_surfaces: [Plans/settings_system_contract_fixtures.json, Plans/Wiring_Matrix.production.json, future Settings eleven-row command/action census, handler-absence, stale-return, accessibility, and no-unregistered-event fixtures]
risk_class: settings_ui_action_owner_or_return_drift
reasoning_tier: high
context_scope: settings_commands_and_route_only_actions
implementation_surfaces: [Plans/UI_Wiring_Rules.md, Plans/Commands_System.md, Plans/Settings_System.md, Plans/settings_system_contract_fixtures.json, Plans/Wiring_Matrix.production.json]
node_compile_hint: {mode: settings_command_and_route_only_wiring, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Settings_System.md#SSYS-018
  - Plans/Settings_System.md#SSYS-019
  - Plans/Settings_System.md#SSYS-022
  - source_ref:chat:settings-reference-review-canon-closure-2026-08-31
preserved_exact_tokens: [cmd.settings.open, cmd.settings.transaction.preview, cmd.settings.transaction.apply, cmd.settings.transaction.rollback, cmd.settings.export, settings.onboarding.open, settings.onboarding.run_again, settings.guided_tour.resume, settings.guided_tour.replay, settings.doctor.open, settings.doctor.remediation.open, pm.settings_route_return.v1, owner_operation_authorized=false]
negative_constraints:
  - Do not mint a command or alias for a route-only UI action.
  - Do not execute Onboarding, Guided Tour resume or replay, Doctor probe, or remediation work from a Settings route action.
  - Do not claim a runtime handler from a declared handler path, schema, static wiring row, or concept simulation.
  - Do not emit or infer an unregistered EventRecord.
owner_hints: [Plans/UI_Wiring_Rules.md, Plans/Commands_System.md, Plans/Settings_System.md, Plans/Wiring_Matrix.production.json]
```

## Product Onboarding typed-local action wiring addendum - 2026-09-01

Product Onboarding remains one bounded modal over the visible, input-blocked application. It does not become a routed page,
nested modal, substitute application frame, or browser-history surface. No browser/route Back or breadcrumb chrome is added;
the existing typed `ui.onboarding.back` control changes only the modal's bounded stage or owner-branch presentation.

The exact current typed-local action census is fourteen:
`ui.onboarding.start`, `ui.onboarding.next`, `ui.onboarding.back`, `ui.onboarding.close`, `ui.onboarding.skip`,
`ui.onboarding.defer`, `ui.onboarding.open_details`, `ui.onboarding.more_ways`,
`ui.onboarding.choose_simple_path`, `ui.onboarding.open_owner_flow`,
`ui.onboarding.run_automatic_preparation`, `ui.onboarding.choose_first_project`, `ui.onboarding.finish`, and
`ui.onboarding.choose_look` (DL-153).
Every actionable control emits exactly one of these IDs. They are not `UICommand`s, catalog aliases, handler names,
EventRecords, or production-wiring rows. The one control inside the modal that emits another typed local action is
the Play reboot moment of the Settings-owned NieR Mode editor panel, which keeps `ui.settings.nier_editor.replay` and
writes nothing (`Plans/Settings_System.md#SSYS-043`).

Each action emits one closed `pm.product_onboarding.action_request.v2` and consumes the exact PWIZ-021 owner definition
for session/stage/currentness, local context, phase-specific command/preflight/commit bindings and focus identity.
`local_context` remains normalized and secret-free; its required/null/gated fields are owned by that schema, not a
second UI wiring field list. It has `additionalProperties=false` semantics:
arbitrary keys, raw payload copies, free-form control payloads, and secret-bearing values are rejected and never logged or
persisted. It resolves to one `pm.product_onboarding.action_result.v2` carrying
`status=applied|disabled|rejected`, before/after stage, resulting session status, closed local effect, session-write flag,
optional continuation snapshot, ephemeral Details state, optional owner route/operation refs,
`production_receipt_ref=null` for local choreography, `owner_mutation_claimed=false`, exact error/disabled reason, focus
return, revision, and continuation generation. Disabled or rejected actions have `local_effect=none`, write no session or
continuation, dispatch no owner route, carry no production receipt, and remain keyboard/focus describable without
activating.

| Typed local action | Required local result boundary |
|---|---|
| `ui.onboarding.start` | Both entry forms use the one Settings first-paint reader and current resolved family/mode. `first_run` uses Basic Dark only when no admitted saved resolution exists, including an unclaimed pre-setup context; `settings_rerun` retains the look on screen. The current preview is non-persistent, makes no `cmd.theme.*` dispatch and cannot overwrite a saved selection. SSYS-065/PWIZ-037 owns the exact accepted-level commit, including Later to No project (DL-281/286/287). |
| `ui.onboarding.choose_look` | Q22: `intent=choose_look` carries the closed `local_context.look_choice` for any of five families (including nier), mode or retained NieR parts/background; only changed fields are non-null. It previews and stores the session choice with `look_previewed`, with no Settings dispatch before the existing exact Project commit/finish boundary. `preview_nier` and independent `nier_mode` are retired. `toggle_look_menu` and `toggle_look_editor` carry look_choice null, toggle disclosure only and keep exact focus return. |
| `ui.onboarding.back` | FO-22: consume PWIZ-021/PWIZ-024’s currently valid answer path, fresh-Review return and safe source-step resume destination. Preserve still-valid answers and existing commit/authorization fences; abandoned steps cannot reappear through Back or a subsequent Continue. |
| `ui.onboarding.defer` | Before modal dismissal, durably write one resumable continuation snapshot preserving exact stage, selected path, active branch, bounded history, revision, continuation generation, initiating Client, and return-focus identity. It does not complete or skip the session and claims no owner mutation. |
| `ui.onboarding.close` | Dismiss the modal and restore initiating focus without marking the session completed, skipped, deferred, or any owner Ready. It does not silently cancel owner work. |
| `ui.onboarding.skip` | Record the explicit `skipped` session outcome without implying Onboarding-path completion or owner readiness. |
| `ui.onboarding.open_details` | Toggle one bounded same-stage Details disclosure ephemerally; write no `OnboardingSession`, launch no owner route/command, and return focus to the Details toggle. |
| `ui.onboarding.more_ways` | A stage disclosure uses `intent=toggle_setup_options`, `choice=other_setup_options|other_project_options`, matching `scope=setup_options|project_options`, and `branch_kind=null`. A branch-local disclosure/step/selection/consent update uses `intent=update_branch_state`, `choice=null`, a canonical non-null `branch_kind`, and only relevant normalized branch/selection/disclosure fields; its result is `disclosure_opened|disclosure_closed|branch_state_updated`. |
| `ui.onboarding.skip` | Whole-session Skip uses `intent=skip_product_onboarding`, `scope=product_onboarding`, `choice=null`, and returns `session_skipped` with skipped session status. Optional Project or Remote Access Skip uses `intent=skip_optional_scope`, `choice=skip_project|skip_remote_access`, matching `scope=first_project|remote_access` and `branch_kind=project|remote-access`, and returns `optional_scope_skipped` while the session stays active. |

When `ui.onboarding.open_owner_flow` or another owner-launch action is available, its typed route/intent dispatches only
the target owner's existing canonical command and sole handler and returns through the revisioned continuation. Product
Onboarding receives no generic mutation handler. The packet candidate tokens `cmd.onboarding.back`,
`cmd.onboarding.cancel`, `cmd.onboarding.continue`, `cmd.onboarding.defer`, `cmd.onboarding.finish`,
`cmd.onboarding.open_details`, `cmd.onboarding.resume`, and `cmd.onboarding.skip` are source-lineage candidate tokens only
and are rejected as commands, aliases, handlers, and production rows because the typed local `ui.onboarding.*` actions
own those semantics. This is separate from UCC-106's eleven retained provider-first command-era tokens, whose count and
lineage remain unchanged.

Schema/fixture validation and concept reference checks cover vocabulary, markup, request/result, required closed
secret-free `local_context`, ambiguous/missing/additional/raw/secret-bearing-context rejection, both `more_ways`
variants, both global/optional `skip` variants, disabled/rejected, modal/focus, durable defer, explicit Skip,
non-completing Close, and ephemeral Details behavior at their declared
evidence layers. They do not prove a native Slint controller, native Storage binding, dispatcher/handler execution,
production persistence, runtime behavior, accessibility certification, motion quality, or visual acceptance.

ContractRef: ContractName:Plans/Planning_Wizard.md#PWIZ-021, ContractName:Plans/Planning_Wizard.md#PWIZ-022, ContractName:Plans/UI_Command_Catalog.md#UCC-106, ContractName:Plans/Wiring_Matrix.md#WM-041, ContractName:Plans/Decision_Log.md#DL-153, ContractName:Plans/FinalGUISpec.md#F3-520, SchemaID:pm.product_onboarding.action_request.v2, SchemaID:pm.product_onboarding.action_result.v2

### UIW-015 - Product Onboarding typed-local request/result closure

```yaml
plan_unit_id: UIW-015
unit_type: wiring_contract
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: |-
  Product Onboarding exposes exactly fourteen typed local ui.onboarding.* actions through the closed action-request and action-result envelopes. Every control has one action, accessible availability/disabled behavior, deterministic local result and focus return, and an owner route only where the action explicitly launches the existing owner command. Every request includes closed normalized secret-free local_context, and more_ways/skip variants are disambiguated by exact intent, scope, choice, branch, and result-effect combinations rather than arbitrary control payload. Defer durably preserves exact continuation, Close is a non-completion dismissal, Skip records a skipped session, and Details is ephemeral/same-stage/non-persistent/owner-command-free. ui.onboarding.choose_look (DL-153) previews the five-family look choice, header Look menu and NieR Adjust editor panel through a closed look_choice, with no owner route, cmd.theme.* or Settings transaction, the exact offered-level selection being committed only at SSYS-065/PWIZ-037's accepted boundary. ui.onboarding.start consumes the one Settings-resolved first-paint look; Basic Dark is the factory/pre-claim fallback only, and settings_rerun retains the look on screen. No cmd.onboarding.* command, alias, handler, EventRecord, production row, full-page route, or breadcrumb chrome is created. Amended Q22, Jared 2026-10-30 (DL-257): the fifth NieR family supersedes independent-override wording; SSYS-043 owns migration and retained Adjust controls. QA round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Q6/Q7: point to the actual backup before asking to unlock it. A Recovery Kit is an untrusted locator plus protected recovery credential, not a storage place, backup payload, NAS password or cloud sign-in. Offer the Kit first, then the explicit no-Kit path to a folder, another device/NAS, or a cloud service. Continue waits for the selected file/folder/device/account and required fields. Validate the locator/trust and reach/authenticate the selected place through its existing owner. An accepted Kit may unlock that backup, but cannot bypass storage authentication. Show Unlock the backup only for a still-locked backup without an accepted unlock; name its selected place. Select a copy, coverage and preview only afterwards. Repointing invalidates the former unlock and snapshot selection. Owner recovery prerequisites, approval, protected secret handling and actual restore/Project commit boundaries remain mandatory; only a verified Backup owner result proves unlock or restore. Q7/H2/H8: a selected choice’s follow-up belongs immediately in a tray joined to that card, before sibling alternatives. One shared joined-choice component owns the join, indentation and line from the parent mark across all twelve affected screens (DL-258; source mechanics stay lineage under DL-260). The parent opens into the tray in every look, with matching edges, no gap or overlapping lower corner/ring; narrow layouts put the parent question note first inside the tray. Arrow keys stay in their own choice list, and the option, its radio and question control never overlap. Apply to backup places/Kit, existing-work origins, work computer checks, sign-up links, Settings copy, remote route and proxy-configuration choices (certificate choices removed by CERT-1 / srv C1), online service kind/address, device notes and connection routes. Naming and Review display the same selected mounted/network source, rather than an empty local-location field. H5: the onboarding owner holds one original inert-state basis for the entire open lifetime. Replacing an already-open screen acquires only newly encountered background nodes; it never re-snapshots nodes already held by that modal as originally inert. Every close/finish/skip path removes only the modal’s own holds, preserves pre-existing inert nodes and restores focus/input. QA2 follow-up N1, integration 6609384fd0; DL-258: A reached backup place is bound to the selected service or device, not a reusable signed-in/ready boolean. Choosing another source, service, device, Kit or folder invalidates its old reach proof, protected access fields, unlock, copy selection and completed bucket check. A late sign-in/check result stays bound to the service/device it authenticated and cannot advance a different current choice. A protected SSH key passphrase unlock belongs to that exact selected key; changing keys requires that key’s own owner-proven access and never inherits another key’s unlock. The Remote Link endpoint belongs only to the Remote Link route; choosing Only at home/local-or-VPN, Tailscale or another route clears it from the reviewed draft. No stale endpoint enters an unrelated route. DL-259, Jared 2026-10-31: ELI5: the wizard bar and Guided Tour bar expose the same Settings-resolved general.interaction.mode through the Settings owner, with values ELI5 and Expert, labels Plain English and Expert, and default ELI5. Both bars reflect the same effective state. Every opened onboarding question tip and prose help section has useful Plain English and technical versions, including FileSafe, service differences, storage, remote access and AI/auth choices, assuming no coding experience. Screen copy, control labels, exact fingerprints, paths and receipt data stay single; dual copy is limited to tips/help (DL-126). A mode change updates an open tip without rewriting a chat reply. Existing cmd.settings.transaction.preview/apply owns the preference; ui.guided_tour.toggle_eli5 is a compatibility local adapter to that shared preference, not a tour-only setting or chat ELI5 command. The predecessor tour_narration_only tag is retired. D3 A: generated proxy settings support Caddy, NGINX and Traefik, with Caddy the default. Nginx Proxy Manager is existing-only: it can be selected as an existing proxy but never sent to a generation/install/export operation. DL-259 CERT-1 / srv C1, Jared 2026-10-31: onboarding offers Make the settings file or I have one already. The first generates/exports Caddy, NGINX or Traefik configuration for the person to add on their own system before the owner’s DNS, reachability and live-connection checks; Caddy is the default. The second only checks the existing proxy route and live connection, with nothing generated. Set it up for me is removed: Puppet Master does not install or host the proxy. The onboarding draft carries proxy_hosting=generate_only or existing_proxy for this new-Server proxy branch and keeps proxy_tls null; it collects no certificate choice. Generating a file proves neither installation nor consent, identity, secure reachability or a live route. For generation, onboarding proxy_kind is exactly caddy, nginx or traefik and maps to reverse_proxy_configuration.proxy_family. The existing-proxy branch may record nginx_proxy_manager but never emits a generated-configuration record; neither branch silently substitutes a family. D6 A: the human signs in on the initiating active device while the AI/tool runs on the selected execution host. Official tool sign-ins and private account roots stay with that tool on that host; direct API keys are held by Puppet Master’s secure credential store on that host. Onboarding, Settings, model selection and Usage share stable account/profile/host/environment references, never provider-name booleans or copied secrets. Protected returns are bound to the exact operation, initiating Client/session/generation and execution host. Changing account, host or route invalidates stale validation; another account of the same provider has a distinct identity. D7 B supersedes the former no-per-Client-node restriction. Native Puppet Master apps on Windows, macOS and Linux have their own built-in Tailscale connection and sign in once through the shared protected auth owner, with no separate Tailscale app install. The same signed PM-owned Go tsnet helper is supervised by its owning PM process. A Server keeps one active node per stable server_id; a native Client installation keeps one active node per stable client_id, independent of Projects, windows, tabs, sessions and Server endpoint selection. Owner-qualified configuration, process, IPC, authorization, egress and secure-state references prevent identity/key sharing or duplicate active nodes. Native Client nodes provide bounded Dial/stream access only to verified PM endpoints, not arbitrary proxying or a Server public listener. Server nodes retain the automatic private listener; Funnel remains Server-only, explicit, off by default and unavailable on Headscale. Human approval and reusable connection identity do not grant PM pairing/trust or work permission. A plain browser tab has no embedded Tailscale connection: it needs Remote Link or a private endpoint reachable through the device’s own Tailscale connection. It cannot be enrolled by a browser sign-in. Existing user-managed host Tailscale stays external and unmanaged. D8 A: onboarding has one FileSafe switch, default on, covering command blocklist, write scope, security filter and pre-write safe points together. Individual controls remain in Settings. The switch expresses a requested owner configuration, never approval to bypass a required guard, an absent allowlist/baseline, failed canonical-path resolution, failed initialization or failed safe-point persistence. Mandatory policy and effective guard state win; a refused change stays refused with a clear reason. No failure silently turns a guard off. DL-259 srv final, 2026-10-31: Creating observes only the reviewed Project creation/open/restore result and its actual prerequisites. It does not run optional remote-access configuration. After that owner settlement, a separate postcommit remote-setup view inside automatic_preparation runs any requested Remote Access continuation, before the normal provider/Free Models continuation; the eleven-stage graph is unchanged. Tailscale/Headscale authorization, new Remote Link output, and configuration-file/export or existing-proxy checks (CERT-1 / srv C1) use their existing domain owners, approvals and truthful results. Later always finishes onboarding and leaves the committed Project intact: it does not wait for optional setup, certify it, undo owner effects or invent readiness. Unstarted setup is deferred; any already-started work obeys the owner’s existing cancel/background rules, and the app shows its actual result or pending state. Existing whole-session ui.onboarding.skip/close semantics supply this exit without a new mutation command. DL-259 srv final, 2026-10-31: what the person actually set up is what the app shows. Enter/finish binds the shell, Settings and status views to the stable Client, Server, Execution Host, route and Project identities supplied by current owner results and registries, with their actual readiness/deferred state. Display names never become IDs, and the reviewed setup plan is intent rather than effective state. Onboarding creates no second account/server/Project registry or durable handoff writer; its initial context is a non-authoritative join of existing owner receipts/projections, followed by their normal updates. No concept-global object, event or store key is a product contract. DL-259 owner answers, Jared 2026-10-31: CERT-1 removes PM certificate administration and every certificate-selection/validation gate; configuration generation and actual PM route checks report only their own result, never certificate validity. CLOUD-1 uses the protected console one-time-code handoff; DESKTOP-RESTORE-1 uses protected native local handoff with no code to type. Both consume Server-owned initial claim authorization through the existing exact claim tuple before separate bootstrap/full restore. REMOTE-CODE-1 is an accepted pre-build protocol check alongside D4; no code grammar, new resolver command or wizard caveat is invented. Existing public-exposure consent and truthful reachability/identity/pairing checks remain. DL-259 late integration, 2026-10-31: consume PWIZ-024’s one current resolved service/variant/address and validation result for the online-copy/import view, its Continue availability/reason and activation. Recheck Protect Connect and restore Continue prerequisites through the same existing owners at activation. Invalid or stale input advances nothing and dispatches no owner action. Existing local onboarding IDs, reviewed commit, protected auth, permission and return fences remain unchanged. DL-259 FO-6/FO-7/FO-8/FO-9, 2026-10-31: redraw/Copy feedback and answered pairing are local view state, not extra onboarding commands or owner transitions. Follow PWIZ-022’s protected-field lifetime, SRV-004’s terminal pairing-result handling, F3-182’s acknowledgment interval and PWIZ-021’s verified Creating phases. Existing typed local actions and domain approval/recovery/export routes remain; refresh never resubmits a consumed result or marks an unexecuted phase complete. DL-259 FO-9 final, 2026-10-31: Creating’s recovery feedback consumes PWIZ-021/PJCT-007’s current accepted owner result. Continue Setup retains the existing cmd.project.resume_creation owner route and its fresh-attempt/retained-recovery fence, never the original creation key. Check again consumes the applicable current owner observation/recovery result; neither action nor refresh may mark unexecuted phases complete or manufacture Project publication. Checklist, block count and stage progress agree on verified settled effects. Existing fourteen local actions, exact return, permission and owner-result adoption rules remain; no new phase, recheck or recovery command is admitted. DL-259 FO-10 final, 2026-10-31: Connect’s existing ui.onboarding.next control consumes PWIZ-025’s current-route reason projection. A visible web-address/Remote Link field or typed-address alternative gets its own actionable reason before a hidden Server-list prompt; the found-list prompt is reserved for that list. Continue’s disabled feedback and Pip use the same cause and common screen copy. The fourteen typed actions, envelopes, owner routes and validation/permission/currentness gates remain unchanged; no new action or dispatch is added. DL-271, 2026-10-31: the existing onboarding/authentication routes distinguish OpenCode server passwords from provider API keys and retain execution-host credential custody (PO-009). Protect’s required fields remain Backup-owner data; its speech is count-neutral and Unlock asks for the recovery phrase without a word-count contract. Shared SSH-key eligibility refuses DSA/RSA-1024 before prior authorization/unlock and before advance/install. Initial live-invitation waiting says No requests yet with Check again, while answered runs keep FO-7’s terminal state. These use existing local actions and owner routes; no new primary command, handler, request field or trust/permission bypass.

  DL-272: preserve exact owner target/generation and protected return for native-Client Sign in, browser fallback, provider additions, retry and source-control Review. New input clears only old refusal feedback, never validation authority. The new Free Models Turn off producer is UIW-047/WM-099, with one Models handler and no new event.

  DL-273, Jared 2026-11-01: Provider choice, profile validation and owner dispatch consume FGI-011’s admitted variants. Hosted Forgejo is not offered; only forgejo_self_managed can identify Forgejo in a current profile or plan. Existing local actions and Forge/auth/Project command routes remain, and refuse a retired variant before accepting or dispatching it. No new handler, command, setting or trust writer is added.

  DL-273, Jared 2026-11-01: Consume the Forge owner’s narrowed provider admission. Forgejo and Gitea are self-managed only; Cursor Origin source control and its native/mirror profiles and inspector are retired. Cursor AI is unchanged. generic_git and generic_host remain transport-only, never aliases that restore retired provider, review, CI, auth or mirror authority.
  DL-273, Jared 2026-11-01: Every Onboarding producer that uses a Source Control service choice consumes PWIZ-024 current Forge admission before auth, discovery, setup or another service-owner handoff. Restored or uncommitted controls and incoming actions must agree with the actual admitted effective selection; no control value or unpicked main draft supplies an alternate authority path. Refusal uses the existing local disabled or rejected settlement.
  FO-22, 2026-11-02: Back, forward and resumed entry consume PWIZ-021/PWIZ-024’s one current-answer navigation rule. Replacing a choice invalidates its inapplicable return steps as well as its incompatible authority; the preserved valid return never revives an abandoned branch or discarded attempt. Existing typed envelopes, local effects, reason/focus settlement and owner permission/currentness fences remain unchanged.

  PJCT-009/PWIZ-037 now shares reviewed setup with New Project and conversion-to-new. Existing fourteen Onboarding action IDs stay exact; New Project launcher/section/Review/Edit/Back are typed local controls over that owner, never cmd.onboarding.* or concept APIs. Current answers invalidate abandoned branch/cache/return/authority and require fresh Review after Edit. N15 Later admits protected AI setup on the named Computer without Project commit and lands in No project; the Project-commit prerequisite remains for Project-bound setup. No live app Planning Wizard/PRD/Orchestrator is synthesized.
gui_related: true
gui_classification_reason: Defines the visible modal controls, activation/result behavior, disabled presentation, focus
  return, and Details disclosure.
split_recommended: false
depends_on:
- PWIZ-021
- PWIZ-022
- UCC-106
- WM-041
- UIW-013
unblocks: []
acceptance_criteria:
- The exact action census is the fourteen named ui.onboarding.* IDs, and every authored control carries exactly one
  typed local action.
- ui.onboarding.choose_look's choose_look intent (Q22 retires preview_nier) carry a closed look_choice with only the
  changed fields non-null and write the session with look_previewed; its two toggles carry look_choice null and write
  nothing; none has an owner route, owner command, cmd.theme.* or Settings transaction (DL-153).
- ui.onboarding.start with source_surface first_run preselects the one Settings-resolved saved look, including
  without a Project; Basic Dark is only the factory/pre-claim fallback. settings_rerun keeps the look on screen
  preselected; neither writes a setting. The preview commits once at the accepted application/Computer or real-Project boundary (F3-520, DL-286).
- Every request/result validates against pm.product_onboarding.action_request.v2 and pm.product_onboarding.action_result.v2
  with closed applied, disabled, and rejected outcomes.
- local_context consumes PWIZ-021's exact closed v2 owner definition, including required nullable phase/command/preflight/Project-commit
  bindings and their gated proofs; the wiring rule does not re-own a field list. Missing/additional/arbitrary/raw/secret-bearing
  context is rejected.
- UI controls preserve the bounded uncreated draft and Settings-owned copy preview until exact Review commit. Precommit
  routes require current owner-issued read-only or selected-source-auth admission and actual owner request validation;
  a route/ref string alone grants nothing. Project-bound paid-provider then Free Models uses the real committed Project;
  N15 Later uses its explicit app/Computer setup binding and ends in No project. Close/resume/Back never undo or repeat
  an admitted owner effect. Consume PWIZ-021, PJCT-007, SSYS-036, MACS-005, and MS-122.
- more_ways stage disclosure and branch-local state updates cannot normalize into each other, and whole-session Skip
  cannot normalize into optional Project/Remote-Access Skip; exact request fields and result effects/statuses prove
  the selected variant.
- Disabled/rejected results have no local effect, write, continuation, owner route, owner operation, or production
  receipt and expose exact accessible reasons.
- Defer persists exact stage/path/branch/history/revision/continuation/initiating-Client/focus return before dismissal;
  Close does not complete; Skip is explicitly skipped; Details remains same-stage and ephemeral.
- The eight named packet candidate cmd.onboarding.* tokens are source-lineage only and receive no command, alias,
  handler, or production row; UCC-106's eleven retired command-era tokens retain their separate lineage count.
- The flow stays a bounded modal with no route-history or breadcrumb chrome, and no static/browser evidence is treated
  as native or runtime proof.
- 'QA round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Q6/Q7: point to the actual backup before asking to unlock
  it. A Recovery Kit is an untrusted locator plus protected recovery credential, not a storage place, backup payload,
  NAS password or cloud sign-in. Offer the Kit first, then the explicit no-Kit path to a folder, another device/NAS,
  or a cloud service. Continue waits for the selected file/folder/device/account and required fields. Validate the
  locator/trust and reach/authenticate the selected place through its existing owner. An accepted Kit may unlock that
  backup, but cannot bypass storage authentication. Show Unlock the backup only for a still-locked backup without
  an accepted unlock; name its selected place. Select a copy, coverage and preview only afterwards. Repointing invalidates
  the former unlock and snapshot selection. Owner recovery prerequisites, approval, protected secret handling and
  actual restore/Project commit boundaries remain mandatory; only a verified Backup owner result proves unlock or
  restore. Q7/H2/H8: a selected choice’s follow-up belongs immediately in a tray joined to that card, before sibling
  alternatives. One shared joined-choice component owns the join, indentation and line from the parent mark across
  all twelve affected screens (DL-258; source mechanics stay lineage under DL-260). The parent opens into the tray
  in every look, with matching edges, no gap or overlapping lower corner/ring; narrow layouts put the parent question
  note first inside the tray. Arrow keys stay in their own choice list, and the option, its radio and question control
  never overlap. Apply to backup places/Kit, existing-work origins, work computer checks, sign-up links, Settings
  copy, remote route and proxy-configuration choices (certificate choices removed by CERT-1 / srv C1), online service
  kind/address, device notes and connection routes. Naming and Review display the same selected mounted/network source,
  rather than an empty local-location field. H5: the onboarding owner holds one original inert-state basis for the
  entire open lifetime. Replacing an already-open screen acquires only newly encountered background nodes; it never
  re-snapshots nodes already held by that modal as originally inert. Every close/finish/skip path removes only the
  modal’s own holds, preserves pre-existing inert nodes and restores focus/input.'
- 'QA2 follow-up N1, integration 6609384fd0; DL-258: A reached backup place is bound to the selected service or device,
  not a reusable signed-in/ready boolean. Choosing another source, service, device, Kit or folder invalidates its
  old reach proof, protected access fields, unlock, copy selection and completed bucket check. A late sign-in/check
  result stays bound to the service/device it authenticated and cannot advance a different current choice. A protected
  SSH key passphrase unlock belongs to that exact selected key; changing keys requires that key’s own owner-proven
  access and never inherits another key’s unlock. The Remote Link endpoint belongs only to the Remote Link route;
  choosing Only at home/local-or-VPN, Tailscale or another route clears it from the reviewed draft. No stale endpoint
  enters an unrelated route.'
- 'DL-259, Jared 2026-10-31: ELI5: the wizard bar and Guided Tour bar expose the same global general.interaction.mode
  through the Settings owner, with values ELI5 and Expert, labels Plain English and Expert, and default ELI5. Both
  bars reflect the same effective state. Every opened onboarding question tip and prose help section has useful Plain
  English and technical versions, including FileSafe, service differences, storage, remote access and AI/auth choices,
  assuming no coding experience. Screen copy, control labels, exact fingerprints, paths and receipt data stay single;
  dual copy is limited to tips/help (DL-126). A mode change updates an open tip without rewriting a chat reply. Existing
  cmd.settings.transaction.preview/apply owns the preference; ui.guided_tour.toggle_eli5 is a compatibility local
  adapter to that shared preference, not a tour-only setting or chat ELI5 command. The predecessor tour_narration_only
  tag is retired. D3 A: generated proxy settings support Caddy, NGINX and Traefik, with Caddy the default. Nginx Proxy
  Manager is existing-only: it can be selected as an existing proxy but never sent to a generation/install/export
  operation. DL-259 CERT-1 / srv C1, Jared 2026-10-31: onboarding offers Make the settings file or I have one already.
  The first generates/exports Caddy, NGINX or Traefik configuration for the person to add on their own system before
  the owner’s DNS, reachability and live-connection checks; Caddy is the default. The second only checks the existing
  proxy route and live connection, with nothing generated. Set it up for me is removed: Puppet Master does not install
  or host the proxy. The onboarding draft carries proxy_hosting=generate_only or existing_proxy for this new-Server
  proxy branch and keeps proxy_tls null; it collects no certificate choice. Generating a file proves neither installation
  nor consent, identity, secure reachability or a live route. For generation, onboarding proxy_kind is exactly caddy,
  nginx or traefik and maps to reverse_proxy_configuration.proxy_family. The existing-proxy branch may record nginx_proxy_manager
  but never emits a generated-configuration record; neither branch silently substitutes a family. D6 A: the human
  signs in on the initiating active device while the AI/tool runs on the selected execution host. Official tool sign-ins
  and private account roots stay with that tool on that host; direct API keys are held by Puppet Master’s secure credential
  store on that host. Onboarding, Settings, model selection and Usage share stable account/profile/host/environment
  references, never provider-name booleans or copied secrets. Protected returns are bound to the exact operation,
  initiating Client/session/generation and execution host. Changing account, host or route invalidates stale validation;
  another account of the same provider has a distinct identity. D7 B supersedes the former no-per-Client-node restriction.
  Native Puppet Master apps on Windows, macOS and Linux have their own built-in Tailscale connection and sign in once
  through the shared protected auth owner, with no separate Tailscale app install. The same signed PM-owned Go tsnet
  helper is supervised by its owning PM process. A Server keeps one active node per stable server_id; a native Client
  installation keeps one active node per stable client_id, independent of Projects, windows, tabs, sessions and Server
  endpoint selection. Owner-qualified configuration, process, IPC, authorization, egress and secure-state references
  prevent identity/key sharing or duplicate active nodes. Native Client nodes provide bounded Dial/stream access only
  to verified PM endpoints, not arbitrary proxying or a Server public listener. Server nodes retain the automatic
  private listener; Funnel remains Server-only, explicit, off by default and unavailable on Headscale. Human approval
  and reusable connection identity do not grant PM pairing/trust or work permission. A plain browser tab has no embedded
  Tailscale connection: it needs Remote Link or a private endpoint reachable through the device’s own Tailscale connection.
  It cannot be enrolled by a browser sign-in. Existing user-managed host Tailscale stays external and unmanaged. D8
  A: onboarding has one FileSafe switch, default on, covering command blocklist, write scope, security filter and
  pre-write safe points together. Individual controls remain in Settings. The switch expresses a requested owner configuration,
  never approval to bypass a required guard, an absent allowlist/baseline, failed canonical-path resolution, failed
  initialization or failed safe-point persistence. Mandatory policy and effective guard state win; a refused change
  stays refused with a clear reason. No failure silently turns a guard off.'
- 'DL-259 srv final, 2026-10-31: Creating observes only the reviewed Project creation/open/restore result and its
  actual prerequisites. It does not run optional remote-access configuration. After that owner settlement, a separate
  postcommit remote-setup view inside automatic_preparation runs any requested Remote Access continuation, before
  the normal provider/Free Models continuation; the eleven-stage graph is unchanged. Tailscale/Headscale authorization,
  new Remote Link output, and configuration-file/export or existing-proxy checks (CERT-1 / srv C1) use their existing
  domain owners, approvals and truthful results. Later always finishes onboarding and leaves the committed Project
  intact: it does not wait for optional setup, certify it, undo owner effects or invent readiness. Unstarted setup
  is deferred; any already-started work obeys the owner’s existing cancel/background rules, and the app shows its
  actual result or pending state. Existing whole-session ui.onboarding.skip/close semantics supply this exit without
  a new mutation command.'
- 'DL-259 srv final, 2026-10-31: what the person actually set up is what the app shows. Enter/finish binds the shell,
  Settings and status views to the stable Client, Server, Execution Host, route and Project identities supplied by
  current owner results and registries, with their actual readiness/deferred state. Display names never become IDs,
  and the reviewed setup plan is intent rather than effective state. Onboarding creates no second account/server/Project
  registry or durable handoff writer; its initial context is a non-authoritative join of existing owner receipts/projections,
  followed by their normal updates. No concept-global object, event or store key is a product contract.'
- 'DL-259 owner answers, Jared 2026-10-31: CERT-1 removes PM certificate administration and every certificate-selection/validation
  gate; configuration generation and actual PM route checks report only their own result, never certificate validity.
  CLOUD-1 uses the protected console one-time-code handoff; DESKTOP-RESTORE-1 uses protected native local handoff
  with no code to type. Both consume Server-owned initial claim authorization through the existing exact claim tuple
  before separate bootstrap/full restore. REMOTE-CODE-1 is an accepted pre-build protocol check alongside D4; no code
  grammar, new resolver command or wizard caveat is invented. Existing public-exposure consent and truthful reachability/identity/pairing
  checks remain.'
- 'DL-259 late integration, 2026-10-31: consume PWIZ-024’s one current resolved service/variant/address and validation
  result for the online-copy/import view, its Continue availability/reason and activation. Recheck Protect Connect
  and restore Continue prerequisites through the same existing owners at activation. Invalid or stale input advances
  nothing and dispatches no owner action. Existing local onboarding IDs, reviewed commit, protected auth, permission
  and return fences remain unchanged.'
- 'DL-259 FO-6/FO-7/FO-8/FO-9, 2026-10-31: redraw/Copy feedback and answered pairing are local view state, not extra
  onboarding commands or owner transitions. Follow PWIZ-022’s protected-field lifetime, SRV-004’s terminal pairing-result
  handling, F3-182’s acknowledgment interval and PWIZ-021’s verified Creating phases. Existing typed local actions
  and domain approval/recovery/export routes remain; refresh never resubmits a consumed result or marks an unexecuted
  phase complete.'
- 'DL-259 FO-9 final, 2026-10-31: Creating’s recovery feedback consumes PWIZ-021/PJCT-007’s current accepted owner
  result. Continue Setup retains the existing cmd.project.resume_creation owner route and its fresh-attempt/retained-recovery
  fence, never the original creation key. Check again consumes the applicable current owner observation/recovery result;
  neither action nor refresh may mark unexecuted phases complete or manufacture Project publication. Checklist, block
  count and stage progress agree on verified settled effects. Existing fourteen local actions, exact return, permission
  and owner-result adoption rules remain; no new phase, recheck or recovery command is admitted.'
- 'DL-259 FO-10 final, 2026-10-31: Connect’s existing ui.onboarding.next control consumes PWIZ-025’s current-route
  reason projection. A visible web-address/Remote Link field or typed-address alternative gets its own actionable
  reason before a hidden Server-list prompt; the found-list prompt is reserved for that list. Continue’s disabled
  feedback and Pip use the same cause and common screen copy. The fourteen typed actions, envelopes, owner routes
  and validation/permission/currentness gates remain unchanged; no new action or dispatch is added.'
- 'DL-271, 2026-10-31: the existing onboarding/authentication routes distinguish OpenCode server passwords from provider
  API keys and retain execution-host credential custody (PO-009). Protect’s required fields remain Backup-owner data;
  its speech is count-neutral and Unlock asks for the recovery phrase without a word-count contract. Shared SSH-key
  eligibility refuses DSA/RSA-1024 before prior authorization/unlock and before advance/install. Initial live-invitation
  waiting says No requests yet with Check again, while answered runs keep FO-7’s terminal state. These use existing
  local actions and owner routes; no new primary command, handler, request field or trust/permission bypass.'
- 'DL-272: preserve exact owner target/generation and protected return for native-Client Sign in, browser fallback,
  provider additions, retry and source-control Review. New input clears only old refusal feedback, never validation
  authority. The new Free Models Turn off producer is UIW-047/WM-099, with one Models handler and no new event.'
- 'DL-273, Jared 2026-11-01: Provider choice, profile validation and owner dispatch consume FGI-011’s admitted variants.
  Hosted Forgejo is not offered; only forgejo_self_managed can identify Forgejo in a current profile or plan. Existing
  local actions and Forge/auth/Project command routes remain, and refuse a retired variant before accepting or dispatching
  it. No new handler, command, setting or trust writer is added.'
- 'DL-273, Jared 2026-11-01: Consume the Forge owner’s narrowed provider admission. Forgejo and Gitea are self-managed
  only; Cursor Origin source control and its native/mirror profiles and inspector are retired. Cursor AI is unchanged.
  generic_git and generic_host remain transport-only, never aliases that restore retired provider, review, CI, auth
  or mirror authority.'
- 'DL-273: Entry and activation checks cover saved control choices independently of the main draft; a retired service
  emits no auth or service-owner request.'
- 'FO-22: Back and resumed-entry wiring consume PWIZ-021/PWIZ-024’s current valid path, fresh-Review return and first-Back
  service-chooser exit. No invalidated branch step or stale authority is restored, and no new typed field or owner
  handoff is introduced.'
validation_surfaces:
- Plans/product_onboarding_contracts.schema.json
- Plans/product_onboarding_contract_fixtures.json
- future native Product Onboarding request/result and accessibility fixtures
risk_class: onboarding_local_action_or_result_wiring_drift
reasoning_tier: high
context_scope: product_onboarding_typed_local_request_result
implementation_surfaces:
- Plans/UI_Wiring_Rules.md
- Plans/Planning_Wizard.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
- Plans/product_onboarding_contracts.schema.json
node_compile_hint:
  mode: product_onboarding_local_action_wiring
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- approved current Product Onboarding source/schema reconciliation
- Plans/Planning_Wizard.md#PWIZ-021
- Plans/product_onboarding_contracts.schema.json
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build/DECISIONS-ONBOARDING.md (Owner questions, Jared 2026-10-31; DL-259)
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build/lanes/srv/REPORT.md — Owner answers C1–C4, Jared 2026-10-31; product-only
  rules, no hints.
- 'DL-260 source lineage only: C.cards with its under slot and o55-under/o55-card-parent classes implement the shared
  joined-choice tray; these source APIs/classes are not native product contracts.'
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build/lanes/onb/REPORT.md — GLM Name/Kept in amendment at 7aafb35322;
  product behavior only.
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build/lanes/fields/REPORT.md — GLM online-service validation and same-kind
  sweep; source implementation serviceChoice and address map are lineage only.
- Concepts/onboarding/opus-5.5/src/js/73-screens-ai.js at cf0ae92b9a; 638b68f169 makes phase-skip feedback immediately
  visible. Source DOM keys, callback helpers and demonstration controls are not product APIs.
- 'PM7 FO-9 final 503368802df57c9d35660d0a89dea15df01afc53 (completes b75da99bef), merged GUI d5a370fc98: 72-screens-review.js
  shownPhases and 55-scenes.js creating props/vars are source lineage, not native API names. Lead 1031175210-c5f1; fields
  report FO-9 final.'
- PM7 FO-10 final 03a02a178b1c386488b4a6f7865f9172cca7990c, merged integration 619cd29955; lead 1031184303-22ee and srv/final-onb
  FO-10 reports. 67-screens-connect.js routeReason/c-route foot and pip.oops copy keys are source lineage, not native
  API/error-grammar admission.
- 'PM7 final batch, lead 1031214952-2d19 (2026-10-31), integration 2819a3def0: FO-11 2a3661f021; FO-12/Unlock 4c6305553d;
  weak-key/waiting view dfbaacbad7. Provider/onboarding/server reports are source lineage only; no concept host, seeded
  situation, artificial delay or helper API is a product requirement. Lead 1031215509-a74e confirms unconditional weak-key
  refusal.'
- DL-272 footage review; integration 7d2dd568be76874ff8b4d3e82bad3701226d248c; lead BATCH-FOOTAGE-REVIEW.md, 2026-11-01.
  Source spellings are lineage, not product API.
- 'Jared 2026-11-01 via PM7 lead: hosted Forgejo is not offered; Forgejo repository-restricted tokens — we can leave
  it for now. Fields8762cda61a658081878344ddff95f9916c1aa0f0 is source lineage only.'
- DL-273, Jared 2026-11-01 via lead1101190655-f8ab; removal of agent-proposed hosted offerings, Cursor AI unchanged.
preserved_exact_tokens:
- ui.onboarding.start
- ui.onboarding.next
- ui.onboarding.back
- ui.onboarding.close
- ui.onboarding.skip
- ui.onboarding.defer
- ui.onboarding.open_details
- ui.onboarding.more_ways
- ui.onboarding.choose_simple_path
- ui.onboarding.open_owner_flow
- ui.onboarding.run_automatic_preparation
- ui.onboarding.choose_first_project
- ui.onboarding.finish
- ui.onboarding.choose_look
- look_choice
- look_previewed
- preview_nier
- toggle_look_menu
- toggle_look_editor
- pm.product_onboarding.action_request.v2
- pm.product_onboarding.action_result.v2
- local_context
- skip_product_onboarding
- skip_optional_scope
- toggle_setup_options
- update_branch_state
- session_skipped
- optional_scope_skipped
- cmd.onboarding.back
- cmd.onboarding.cancel
- cmd.onboarding.continue
- cmd.onboarding.defer
- cmd.onboarding.finish
- cmd.onboarding.open_details
- cmd.onboarding.resume
- cmd.onboarding.skip
negative_constraints:
- Do not register, alias, normalize, wire, or assign handlers to packet candidate cmd.onboarding.* tokens.
- Do not fabricate an owner mutation, production receipt, EventRecord, or durable write from local Details or a disabled/rejected
  result.
- Do not conflate Close, Skip, Defer, Finish, or Ready state.
- Do not accept open-ended local_context, arbitrary/raw payload copies, secret-bearing values, or ambiguous more_ways/skip
  combinations.
- Do not turn Product Onboarding into a page, nested modal, route-history surface, or breadcrumb flow.
- Do not claim native Slint, Storage, dispatcher, handler, runtime, accessibility, motion, or visual proof from schemas,
  fixtures, static assertions, or browser checks.
owner_hints:
- Plans/UI_Wiring_Rules.md
- Plans/Planning_Wizard.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
```
## Server/Egolite Alias, Local-Action, And Handler-Truth Rules - 2026-09-01

The 171-row command-gap adjudication and six retained Egolite rows obey four closed UI rules:

1. A primary UI command resolves through one canonical owner, exact typed request/result/error/availability/permission contract, and one sole planned handler target. The control stays disabled with an accessible `handler_unavailable` reason until native evidence exists.
2. A compatibility spelling normalizes to its exact target before availability, permission, policy, or dispatch. The source has no registration, handler, state projection, production row, persistence, or EventRecord. Only compatibility/source receipt identity may preserve the invoked spelling.
3. A presentation-only packet spelling is replaced by an exact typed `ui.*` action. It preserves currentness, focus, keyboard/accessibility, viewport, and exact return state but receives no semantic-domain command or production UICommand row.
4. A rejected spelling is inert. Its reason and safe exact replacement guidance remain visible to maintainers and audits, but it cannot dispatch.

Every intended GUI consumer uses owner data and the same command/action identity. Settings, Product Onboarding, and Doctor remain consumers/routers; they cannot privately authenticate, install, update, move, back up, restore, browse, test, or operate source control. Static concept JavaScript remains simulation only.

USER-PROJECT-UNARCHIVE-REGISTRY-20260911 removes row 128 from presentation-only classification. The retained `ui.project.restore_archived` entry constructs `cmd.project.unarchive` through the existing Project request/result family before every gate; it is not a read-only local action, independent dispatch identity, or local registry writer. PJCT-002 owns persisted archived-to-listed semantics, and WM-050 binds its one production-intent route. All consumers remain disabled until the owner is available and show success only from its verified persisted/readback result.

### UIW-016 - Server And Egolite Exact Dispatch Boundary

```yaml
plan_unit_id: UIW-016
unit_type: ui_wiring_rule
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: |-
  Server/Egolite controls use one exact primary dispatch route or one typed local UI action; aliases normalize before permission and dispatch, rejected spellings remain inert, and every route preserves availability, disabled reason, accessibility, exact return, reverse consumers, and static-versus-native truth.

  Application settings-home/account-readiness and No project Server controls retain the actual Server, tagged Host/Environment, initiating Client and exact return generation. settings.follow carries read-only Settings delivery only, never Project/content authority. New trust/home/copy routes must use the command/contract freezes of their existing owners, with handler_unavailable before native implementation.
gui_related: true
depends_on: [CS-073, UCC-151, WM-050]
unblocks: []
acceptance_criteria:
  - No visible control dispatches an alias, local predecessor, rejected spelling, or unregistered family root.
  - Every primary control and intended consumer uses the same exact target availability and accessible disabled reason.
  - Every typed local action has owner-local currentness/focus/return behavior and no domain mutation or EventRecord.
  - Restoring an archived Project routes through cmd.project.unarchive before all gates; the old UI entry cannot privately save a registry change or fabricate navigation-only success, and receives no second handler or production row.
  - Concept simulation, schema validation, catalog presence, and planned target strings never claim native runtime readiness.
validation_surfaces: [Plans/Wiring_Matrix.production.json, Plans/Wiring_Matrix.production.exclusions.json, Plans/touch_closure.json, scripts/pm-touch-closure-verify.py]
risk_class: ui_alias_bypass_or_phantom_runtime_claim
reasoning_tier: high
context_scope: server_egolite_ui_dispatch_boundary
implementation_surfaces: [Plans/UI_Wiring_Rules.md, Plans/Wiring_Matrix.production.json, Plans/touch_closure.json]
node_compile_hint: {mode: ui_wiring_rule_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [source_ref:server-command-gap-adjudication:rows-1-171, source_report:scratchpad/pm-integration-20260831/authority-repairs/server-gap-adjudication/production-wiring-manifest/production-wiring-exact-map.json#92-command-denominator]
negative_constraints: [No alias dispatch., No local domain command., No Doctor/Settings private owner., No fake native proof.]
```

## Central Touch Command/GUI Closure Rule Addendum - 2026-09-01

For every non-blocked Touch primary command, the closure gate resolves the primary row through its Touch profile and production entries, requires at least one entry, and requires all entries for that command to name one identical handler. An alias must normalize before permission and dispatch and must have no peer production entry. A blocked false-inventory token must have neither a handler nor a production entry. GUI coverage means an exact intended route, typed availability/disabled reason, accessible action semantics, result/error settlement, and deterministic return; it does not require inventing a synthetic visible control where no user route is intended.

The September 1 closure preserves the same dispatch rule while changing the machine census to 425 primaries (424 actionable plus one blocked false inventory), 55 aliases, 101 typed local actions, seven presentation rows, 588 Touch rows, 87 profiles, and 1065 production entries. Forge adds nine event-silent primaries, Backup/Restore adds sixteen, and Remote Access replaces four component/Serve primaries with three built-in-connector primaries plus four compatibility-only aliases. Those aliases have no peer control, state selector, handler, production row, persistence, or EventRecord.

Amended 2026-10-31 (DL-270): these counts are the September 1 census and do not yet include the DL-270 surfaces: storage health with its verified reclaim action (SP-340, F3-457), the last verified backup and what a restore from it would lose (BRS-031, F3-528), and the record inspector (SP-339, F3-666). Storage health and the backup-status lines are projections and get no row (UIW-046); the reclaim action and the record inspector use the existing rows settings.storage_retention.compaction_request and storage.value.open; and load-older adds one production row, assistant.chat.history.load_older for cmd.chat.load_older (WM-098). The next census counts that row.

### UIW-017 - Exact Touch Command/GUI/Handler Closure

```yaml
plan_unit_id: UIW-017
unit_type: gui_wiring_rule
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: 'Every actionable Touch primary command must have production wiring and exactly one handler identity
  across all GUI consumers; aliases and blocked false inventory must have no peer wiring, and reverse coverage must not
  create synthetic controls. UIW-017 owns Plans/touch_closure_action_sources.json, the bounded static product action
  census used by Touch discovery independently of the Touch crosswalk and production wiring. Its system-local, Guided
  Tour, and required Home layout action lists reference the existing semantic owners. The census is not a command catalog,
  concept build input, native execution evidence, or readiness admission. DL-259 D7 B, Jared 2026-10-31: the existing
  Tailscale connector commands serve either their Server owner or the initiating native Client’s local connector. Request,
  result, error, availability, permission, IPC and receipt preserve connector_owner, owner_client_id and the native installation
  reference. Native ownership has no owner server_id; client/connector/policy/session generations replace Server/endpoint/route/trust
  generations for that local operation. The native owner must equal the initiating Client; cross-owner returns fail closed.
  Server-owned records and compatibility aliases retain their prior fences. Native Settings, onboarding and Doctor reuse
  the same handlers and command IDs; they grant neither Server listeners/Funnel nor pairing/trust/work authority. Browser
  tabs cannot select native ownership. All routes remain handler_unavailable until executable evidence exists. Amended
  2026-10-31 (DL-270): the system-local action list is to gain entries for storage health and reclaim (SP-340, F3-457),
  the last verified backup and restore-loss display (BRS-031, F3-528) and the record inspector (SP-339, F3-666; opens
  through cmd.storage.open_value). Reclaim resolves to the existing cmd.storage.compaction.request. pm db dump, pm inspect,
  pm tail and pm export are command-line entry points that wire to the same handlers as the inspector, not separate dispatchers.
  The file has none of these entries yet.'
gui_related: true
gui_classification_reason: The rule closes bidirectional command-to-GUI reachability, accessibility, disabled behavior, and focus return.
depends_on: [UIW-016, CS-074, UCC-152, WM-051]
unblocks: []
acceptance_criteria:
- The Touch verifier fails on missing production coverage, competing handler identities, alias peer rows, blocked-token
  wiring, missing GUI routes, or stale profile refs.
- Rebinding uses exact semantic equivalence and never relabels a nearby non-equivalent action.
- Static, concept-simulated, and native-runtime claims remain separate.
- Plans/touch_closure_action_sources.json remains an independent static census; the verifier rejects action drift and
  unresolved semantic-owner references against the existing schema, catalog, and Touch contracts.
- 'DL-259 D7 B, Jared 2026-10-31: the existing Tailscale connector commands serve either their Server owner or the initiating
  native Client’s local connector. Request, result, error, availability, permission, IPC and receipt preserve connector_owner,
  owner_client_id and the native installation reference. Native ownership has no owner server_id; client/connector/policy/session
  generations replace Server/endpoint/route/trust generations for that local operation. The native owner must equal the
  initiating Client; cross-owner returns fail closed. Server-owned records and compatibility aliases retain their prior
  fences. Native Settings, onboarding and Doctor reuse the same handlers and command IDs; they grant neither Server listeners/Funnel
  nor pairing/trust/work authority. Browser tabs cannot select native ownership. All routes remain handler_unavailable
  until executable evidence exists.'
validation_surfaces: [Plans/touch_closure_action_sources.json, python3 scripts/pm-touch-closure-verify.py --json]
risk_class: gui_command_reverse_coverage
reasoning_tier: high
context_scope: touch_command_gui_closure
implementation_surfaces: [Plans/UI_Wiring_Rules.md, Plans/touch_closure.json, Plans/touch_closure_action_sources.json, scripts/pm-touch-closure-verify.py]
node_compile_hint: {mode: exact_touch_gui_closure, create_worknodes: false, create_nodeseeds: false}
source_lineage: [Plans/Wiring_Matrix.md#WM-051]
preserved_exact_tokens: [Plans/touch_closure_action_sources.json]
negative_constraints: [Do not mint false domain commands for ephemeral presentation., Do not invent synthetic controls solely to satisfy a census.]
compile_disposition: extend_existing_owner
```

## Puppet Master Assistant Redesign Wiring Rules - 2026-09-03

The Assistant redesign adds fifty-five production-intent wiring rows under the `assistant_redesign.*` element namespace. The following rules govern them and any later row in the same families.

**One producer, one command, one handler.** Every mutating Assistant control names exactly one registered command ID and exactly one sole future target handler. A control that cannot name a registered command renders disabled with `command_not_registered`. A page-local action ID, an alias, a fixture, a client timer, or a toast may never stand in for an unregistered command, and a successful-looking receipt may never be produced by the surface itself.

**View-local intents are declared, not disguised.** Three rows carry a view-local or owner-internal effect rather than a user-facing command: composer text entry updating the `ComposerBuffer`, parent To-Do expansion, and Plan view switching between Rich Text and Markdown. Each is declared explicitly as `(view-local intent)` in its wiring row. A view-local intent must not emit a domain event, must not write a `TodoTransition`, and must not be presented in the catalog as a command.

The redesigned Usage page (2026-10-09) is not an Assistant redesign row, but its view-local controls follow the same declaration: Live / Paused is a view-local intent with no catalog command or production wiring row, as `Plans/UI_Command_Catalog.md#UCC-147` records.

**Availability and disabled reason come from the owner.** Every row reads `state.assistant_redesign.<selector>.availability` and `state.assistant_redesign.<selector>.disabled_reason` from its semantic owner before dispatch. A surface that cannot read the owner projection renders the control disabled rather than optimistic, and it announces the exact owner reason rather than a generic one.

**Negative paths are part of the wiring row.** Each row declares the specific thing it must not do — no Draft UI, no direct Plan edit, no bulk To-Do completion, no unrelated composer text on a component send, no auto-resume after a manual stop, no provider-native state read back as canonical. A wiring row whose negative path is not asserted by a test is not closed.

**Manual stop outranks every automatic producer.** Any row whose producer is a schedule, an execution window, a quota resume, Crew Auto, Goal continuation, or a provider retry must re-check the latched `user_stop_epoch` immediately before dispatch and abort with the exact failed clause when it has moved.

**Read-only advisors are never in the mutation path.** Back Seat Driver rows produce advice records and projections only. No BSD row may be a precondition of a primary-flow row, and no primary-flow row may read BSD health to decide whether it may proceed.

**Exact-version targets revalidate.** Any row that dispatches against a Plan, a message snapshot, or a frozen review target carries the exact version and hash, revalidates immediately before dispatch, and aborts rather than rebinding to a newer target.

### UIW-018 - Assistant Redesign Row Discipline And Declared View-Local Intents

```yaml
plan_unit_id: UIW-018
unit_type: wiring_rule
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: >-
  Every Assistant redesign wiring row names one producer, one registered command ID, and one sole future target handler, reads its owner availability and exact disabled reason from the declared state selectors before dispatch, and renders disabled with command_not_registered when no registered command exists. A row carrying a view-local or owner-internal effect rather than a user-facing command is declared explicitly as a view-local intent, emits no domain event, writes no transition record, and receives no catalog command row. Each row declares its specific negative path and is not closed until a test asserts it. A row whose producer is a schedule, window, quota resume, Crew Auto, Goal continuation, or provider retry re-checks the latched user_stop_epoch immediately before dispatch and aborts with the exact failed clause when it has moved. Back Seat Driver rows produce advice records and projections only and may never be a precondition of a primary-flow row. Rows dispatching against a Plan, message snapshot, or frozen review target carry the exact version and hash, revalidate immediately before dispatch, and abort rather than rebinding.
gui_related: true
gui_classification_reason: These rules govern how every Assistant control resolves availability, dispatch, and disabled state.
depends_on: [UIW-017]
unblocks: []
acceptance_criteria:
  - Every row names one command or is declared a view-local intent.
  - No page-local action, alias, fixture, timer, or toast simulates a registered command.
  - Every declared negative path has an asserting test.
  - Automatic producers re-check the stop epoch immediately before dispatch.
  - No primary-flow row depends on BSD health.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: simulated_command_success_or_undeclared_local_action
reasoning_tier: high
context_scope: assistant_redesign_wiring_rules
implementation_surfaces:
  - Plans/UI_Wiring_Rules.md
  - Plans/Wiring_Matrix.production.json
  - Plans/UI_Command_Catalog.md
node_compile_hint:
  mode: static_wiring_rule_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - pm-assistant-implementation-2026-09-02-recovered:machine/wiring.json
  - pm-assistant-implementation-2026-09-02-recovered:05_GUI_WIRING_MATRIX.md
  - pm-assistant-implementation-2026-09-02-recovered:DRY-004
preserved_exact_tokens:
  - "command_not_registered"
  - "handler_unavailable"
  - "user_stop_epoch"
negative_constraints:
  - Do not let a view-local intent emit a domain event or a transition record.
  - Do not make a primary-flow row depend on Back Seat Driver.
  - Do not rebind an exact-version dispatch to a newer target.
owner_hints:
  - Plans/UI_Wiring_Rules.md
```

## Assistant redesign: what belongs in the production wiring matrix (2026-09-03)

`Plans/Wiring_Matrix.production.json` is the register of **registered
GUI → command → handler** wiring. Its schema requires every row to name a
`ui_command_id` matching `^cmd\.…`, and that requirement is load-bearing: a row
in this file asserts that a real command identity exists for the element.

A **view-local or owner-internal effect is therefore not a row here.** The
Assistant redesign initially carried sixteen such rows, each named
`(view-local intent) …` and each marked `proposed_census_required` in the source
packet — that is, explicitly *not* registered. They have been removed from the
production matrix. Their behaviour remains specified in their owner documents;
what they never had was a command identity, and inventing one to satisfy the
schema would have made this file claim a registration that does not exist.

The removed rows, with their owners:

| Packet row | Effect | Owner |
|---|---|---|
| W-001 | local ComposerBuffer update | `Plans/storage-plan.md` |
| W-012 | internal continuation evaluation | `Plans/Goal_Runtime_System.md` |
| W-021 | To-Do work binding | `Plans/ToDo_Runtime.md` |
| W-022 | To-Do transition | `Plans/ToDo_Runtime.md` |
| W-026 | existing questionnaire submit | `Plans/PRD_Builder.md` |
| W-027 | research capability request | `Plans/Collaborative_Workflows.md` |
| W-028 | BrainStorm vote action | `Plans/Collaborative_Workflows.md` |
| W-031 | Review internal result | `Plans/Collaborative_Workflows.md` |
| W-032 | Review vote action | `Plans/Collaborative_Workflows.md` |
| W-033 | Review finalize action | `Plans/Collaborative_Workflows.md` |
| W-037 | BSD internal trigger evaluator | `Plans/Back_Seat_Driver.md` |
| W-038 | BSD internal hold | `Plans/Back_Seat_Driver.md` |
| W-039 | BSD internal reconfirm | `Plans/Back_Seat_Driver.md` |
| W-048 | scheduling internal eligibility | `Plans/Scheduling_and_Quota_Resume.md` |
| W-050 | internal memory policy | `Plans/Assistant_Memory.md` |
| W-053 | internal title admission | `Plans/Assistant_Plan_Runtime.md` |

Two further corrections were made at the same time, and the rules behind them
apply to every future row:

- **A wiring row names one command, never a family.** `cmd.chat_room.promote_to_*`
  was expanded into the three commands the catalog actually carries:
  `promote_to_goal`, `promote_to_plan`, `promote_to_todo`.
- **`ui_element_id`'s first segment carries no underscore** (`^[a-z][a-z0-9]*`),
  so the redesign namespace is `assistant.redesign.…`, not `assistant_redesign.…`.
  The entry keys are unchanged; only the element identity is.

### Denominator note for `scripts/pm-touch-closure-verify.py`

That verifier pins `production_wiring_entry_count` to an exact expected value so
an unnoticed change to this file is caught. The redesign deliberately adds 41
rows, taking the file from 1066 to **1107** entries. The pin has **not** been
moved here: quietly editing a drift detector's expected value is the opposite of
what it is for. Updating it from 1066 to 1107 is a one-line owner decision that
should be made deliberately, and `validate_touch_closure` will keep reporting the
drift until it is.

### Handler-identity census (2026-09-03)

Every one of the redesign's 84 commands was censused against the handler identity
declared in `Plans/UI_Command_Catalog.md` and `Plans/Commands_System.md`. The two
catalogs agreed with each other on all 84; the wiring matrix did not, and now does.
**Result: 0 commands bound to more than one handler identity.**

What the census corrected:

- **43 wiring rows named a handler that the catalog does not declare.** They had
  been derived from the command's own namespace (`cmd.chat.todos.open` →
  `handlers::chat::todos_open`) rather than read from the catalog, which binds that
  command to its owner (`handlers::todo_runtime::todos_open`). Deriving a handler
  name from a command name is not a census; the catalog is the register and the
  rows now read it.
- **Two pre-Goal-V2 rows** (`catalog.chat_goal_start`, `catalog.chat_goal_update`)
  still pointed at `handlers::chat::goal_*` while the catalog had moved the binding
  to `handlers::goal_runtime::goal_*` under the simplified Goal runtime. Aligned.
- **`cmd.bsd.set`** was bound to both `handlers::back_seat_driver::set_mode` and the
  alias `handlers::bsd::set`, with a parallel `BSDModeSetRequest` contract family.
  `Plans/Back_Seat_Driver.md` §17 already said in prose that the alias must not be
  admitted and the existing binding wins; the catalog rows now match its own rule.
- **`cmd.settings.open`** carried the prose placeholder `existing Settings handler`,
  which is not an identity. Bound to `handlers::settings::open_route`.

One binding is **new and wants an owner's confirmation**: `cmd.chat.revert` had no
handler identity declared anywhere in either catalog, only prose saying it "routes
through the canonical FileSafe file-restore pipeline". Its wiring row carried the
placeholder `existing FileSafe handler`, which fails the handler pattern. It is now
`handlers::filesafe::restore_turn_manifest` — a name chosen to match the convention
and the command's documented behaviour, not one read from a register. If FileSafe's
owner spells it differently, this is the one place to change.

## Additive Correction v4: wiring coverage and the internal-producer register (2026-09-03)

`PM_Assistant_v2_Additive_Correction_v4` supplies 51 wiring rows (`CW-001..CW-051`). They split
along the rule already established in the section above: **a production wiring row names one
registered command.** The schema enforces `ui_command_id` against `^cmd\.…`, and inventing a
command identity to satisfy that pattern would make this register assert a registration that
does not exist.

### Command-bearing rows — revised in place

Twenty-seven existing production entries carry the correction. None is new: the branch-current
census found every command the correction touches already registered, so the correction adds
acceptance checks and correction-specific test rows rather than rows.

| Packet rows | Production entry |
|---|---|
| CW-004, CW-009 | `assistant.redesign.w_016.chat_plan_build` |
| CW-022 | `assistant.redesign.w_017.chat_plan_build_with_crew` |
| CW-008, CW-010 | `assistant.redesign.w_018.chat_plan_schedule_build` |
| CW-011 | `assistant.redesign.w_020.chat_plan_export` |
| CW-012 | `assistant.redesign.cmd.chat_plan_open_details` |
| CW-013, CW-048 | `assistant.redesign.cmd.chat_plan_view_set` |
| CW-005 / CW-006 / CW-007 / CW-047 | `…w_007.chat_goal_pause` / `…w_008.chat_goal_resume` / `…w_009.chat_goal_cancel` / `…w_010.chat_goal_update` |
| CW-014, CW-015 | `assistant.redesign.cmd.collaboration_configure` |
| CW-016, CW-019 | the four `…collaboration_start` entries (w_023, w_025, w_030, w_034) |
| CW-024 | `assistant.redesign.cmd.collaboration_reconfigure` |
| CW-018 | `assistant.redesign.w_024.chat_crew_auto_set` |
| CW-029 / CW-030 / CW-031 | the three `chat_schedule_message*` entries |
| CW-033 | `assistant.redesign.w_002.chat_attachment_add` |
| CW-034 | `catalog.chat_add_file_reference` |
| CW-035 / CW-036+CW-049 / CW-050 / CW-037 | the four `browser_component_*` entries |
| CW-051 | `assistant.redesign.cmd.chat_todos_toggle_parent` |

Each revised entry gained the correction's acceptance checks and correction test rows under the
`wiring.correction_v4.*` prefix, covering the negative, race, restart, stale-target, and
provider-degradation paths the correction requires. Their `evidence_required` text now names the
`CW-` rows that produced them and repeats that a production-intent row proves no runtime fact.

### Internal-producer rows — owner-documented, not matrix rows

The remaining twenty-four `CW-` rows have **no command identity**. Twenty-three describe
owner-internal producers, projectors, and reducers; CW-046 is concept comparison lineage
only (CONCEPT-017), with no runtime producer. All twenty-four stay out of this register
for the same reason the sixteen view-local rows did.
The product behaviour follows the same producer → handler → durable effect → consumer →
failure shape in its owner documents:

| Packet rows | Internal producer | Owner |
|---|---|---|
| CW-001 | question admission and budget projection | `Plans/Assistant_Plan_Runtime.md` (QMAX-005..016) |
| CW-002, CW-045 | Settings transaction and question-limit migration | `Plans/Settings_System.md`, `Plans/storage-plan.md` (MIG-001..003) |
| CW-003 | `AssistantPlanProgressProjector` recompute | `Plans/Assistant_Plan_Runtime.md` (PPROG-002, CDRY-002) |
| CW-010 | scheduler plan dispatch | `Plans/Scheduling_and_Quota_Resume.md` (PSCHED-004, PSCHED-013) |
| CW-017 | modal close / draft discard | `Plans/Collaborative_Workflows.md` (MODAL-004) |
| CW-020, CW-021 | ComposerBuffer BrainStorm config and held request | `Plans/Collaborative_Workflows.md` (MODAL-011..012) |
| CW-023 | participant failure and timeout dispositions | `Plans/Collaborative_Workflows.md` (PART-001..006) |
| CW-025, CW-026, CW-027, CW-028 | Review, BrainStorm, Crew and Chat Room reducers | `Plans/Collaborative_Workflows.md` (PART-007..019) |
| CW-032 | `internal.scheduler.dispatch_scheduled_message` | `Plans/Scheduling_and_Quota_Resume.md` (SMSG-006, SMSG-010..011) |
| CW-038, CW-039, CW-040 | To-Do graph mutation, list replacement, late-event gate | `Plans/ToDo_Runtime.md` (TDG-001..012) |
| CW-041, CW-042 | embed render and artifact retention | `Plans/Runtime_Artifacts_Panel.md` (PDET-008..012, PDET-006) |
| CW-043, CW-044 | Goal completion predicate and replay | `Plans/Goal_Runtime_System.md` (GREPLAY-003..010) |
| CW-046 | concept comparison lineage; excluded from production wiring | CONCEPT-017 (source-only; no runtime producer) |

### CDRY-012 — What a complete row covers

Production wiring covers the whole path for every correction surface: GUI or internal
producer → command or intent → sole handler → owner record, event or receipt →
projector → every GUI consumer, including the failure and recovery paths. Reverse
coverage is mandatory, because it is the only thing that detects an orphan control or
an invisible effect; validating command-to-handler rows alone is not sufficient
coverage and never closes this requirement.

### Reverse coverage for the correction

Reverse coverage is what detects an orphan control or an invisible effect, so the correction's
new projections each name their consumers explicitly in the owner document and in the revised
`acceptance_checks`:

- `PlanProgressProjection` → Rich status markers, the Markdown gutter, the Plan card summary, and
  Plan Details. Every consumer reads the same projection; none keeps a private copy, and a stale
  projection is disclosed rather than rendered as current.
- `PlanExecutionAttentionProjection` → the Build control's secondary line and its allowed
  actions.
- `PlanningQuestionBudgetProjection` → the questionnaire host, Plan and Deep Plan Details, and
  the BrainStorm modal.
- `ScheduledMessageProjection` → the thread schedule card and its Details.
- `ParticipantDisposition` and `CollaborationCompletionProjection` → the workflow card,
  participant rows, the full panel, Activity, and Usage.
- `ToDoListReplacementDisposition` → the To-Dos Activity list and, through the projector, Plan
  progress.

### Accessibility

`CONCEPT-020` puts accessibility outside this correction. The `accessibility_contract` block
remains a schema requirement on every entry and is untouched; no correction failure is raised for
accessibility, and no pre-existing accessibility behaviour is removed.

### Additive Correction v4: five tokens that must stay unregistered (2026-09-03)

`validate_wiring_matrix` scrapes `cmd.*` tokens out of `Plans/UI_Command_Catalog.md`
and requires a production row for each. The correction's catalog section ends with an
explicit list of command ids it **forbids creating** — and the scraper read that list
as five new registrations.

Giving them rows would have made this register assert exactly the identities the
correction exists to prevent. They are recorded in
`Plans/Wiring_Matrix.production.exclusions.json` instead, each with its reason:

| Token | Why it must not exist |
|---|---|
| `cmd.chat.plan.build_as_goal` | Build as Goal is `cmd.chat.plan.build` with `execution_topology: goal_driven` (PGOAL-002, CDRY-004). |
| `cmd.chat.plan.export_report` | The execution report is `cmd.chat.plan.export` with `content_kind: execution_report` (CDRY-005). |
| `cmd.chat.plan.progress.set` | Progress is a derived projection; `internal.plan_progress.recompute` is an owner action, not a command (PPROG-018, CDRY-002). |
| `cmd.chat.add_folder_reference` | A folder is added through `cmd.chat.attachment.add` with `semantic_kind: folder` (FOLDER-003). |
| `cmd.browser.component.recapture` | Recapture reuses `cmd.browser.component.pick` so one flow owns identity creation (BSTALE-004). |

This is a fifth exclusion class beside the four the file already recorded: **a token
that appears in the catalog only inside an explicit "deliberately NOT registered"
list.** A future correction that names forbidden ids in prose should add them here at
the same time.

## Working Notebook Wiring Disposition Addendum (2026-09-05)

Packet `PM-WNC-2026-09-05-v1`. The three Working Notebook command rows (`cmd.chat.open_working_notebook`, `cmd.chat.request_fresh_context`, `cmd.orchestrator.open_notebook`) are catalog-registered candidates awaiting runtime wiring: no production rows are added to `Plans/Wiring_Matrix.production.json` in this Plans wave because no handlers exist, and rows here would fabricate registration. Until their production rows land, any surfaced control naming them renders disabled with `command_not_registered` (fail-closed, per Rule 2 and the Assistant redesign disabled-render rule). No view-local shadow intents are declared for notebook actions; UI/slash/palette paths reuse the same authoritative commands where offered.

```yaml
plan_unit_id: UIW-019
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: Working Notebook commands are catalog-registered candidates without production wiring rows; this wave adds none because no handlers exist. Surfaced controls fail closed with command_not_registered until production rows land, no view-local shadow intents are declared, and UI/slash/palette/NL paths reuse the same authoritative commands.
gui_related: true
gui_classification_reason: Wiring rules govern interactive UI element behavior.
depends_on: [UIW-018, UCC-158]
unblocks: []
acceptance_criteria:
  - No production wiring row exists for a command without a registered handler.
  - Candidate controls render disabled with truthful reasons rather than silently working.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: fabricated_registration
reasoning_tier: high
context_scope: ui_wiring
implementation_surfaces: [Plans/UI_Wiring_Rules.md, Plans/Wiring_Matrix.production.json, Plans/UI_Command_Catalog.md]
node_compile_hint: {mode: wiring_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - source_packet:PM-WNC-2026-09-05-v1:WNC-X05
preserved_exact_tokens: ["command_not_registered", "fail-closed", "view-local intent"]
negative_constraints:
  - Do not add wiring rows that claim handlers which do not exist.
owner_hints: [Plans/UI_Wiring_Rules.md]
```

ContractRef: ContractName:Plans/UI_Wiring_Rules.md, ContractName:Plans/UI_Command_Catalog.md

## Cumulative v3 Production Wiring and Action Chaining Specification (2026-09-07)

This section incorporates the cumulative production wiring rules, action chaining order, and
handler dispatch invariants in accordance with APR-023 and APR-050.

### 16. Wiring DRY Invariants and Action Chaining Teardown (APR-023, APR-050)

- **Single Semantic Handler Path:** Every product operation enforces exactly one semantic owner and
  one canonical command/handler route. Multiple UI entry points (e.g., Assistant wand menu,
  context menus, keyboard shortcuts, Settings panels) must wire to the identical canonical command ID
  rather than introducing duplicate dispatchers or competing handlers.
- **Settings Action Rows Reuse Their Owner (2026-09-27):** No Settings action row opens a generic
  "What this does" preview whose only effect is to report the action as requested. Each action row
  either routes to the owner surface that performs the job (for example Choose widgets to the Home
  dashboard's widget picker, Search all settings to `settings.search.focus`) or runs a Settings flow
  (form, check, confirm, list or order) that dispatches the owner's existing canonical command and shows
  the owner's disabled reason when it is unavailable. The Settings Reset the layout row dispatches the
  same `cmd.workspace_layout.reset` as the Home menu after one confirmation. No Settings-specific command
  ID, handler or production wiring row is created for these routes (`Plans/Settings_System.md#SSYS-039`).
  Amended 2026-10-09 (DL-180): the dashboard is a tab kind and several boards may be open, so Choose widgets
  opens the widget picker of the Home dashboard tab (`dashboard:home`) wherever that tab is, revealed by the one
  opening module, and each dashboard tab keeps its own widgets (`Plans/Widget_System.md#WS-030`,
  `Plans/FinalGUISpec.md#F3-638`); the layout row is now labelled Restore home layout
  (`general.startup.reset-home-layout`, `Plans/Settings_System.md#SSYS-050`) and keeps every open tab.
- **Declared Action Chaining and Teardown Order (APR-050):** Application reset hooks, workspace
  reloads, and component unmount sequences enforce deterministic, declared action chaining where each
  subsystem owner is invoked exactly once:
  1. *Animation and Timer Teardown:* Working activity indicators (`Orbit`, `Step Rail Simple`)
     cancel active RAF loops, clear tick timers, and unsubscribe DOM listeners cleanly.
  2. *Draft and Buffer Preservation:* Uncommitted user inputs in the composer or configuration
     modals remain in durable thread drafts or are gracefully cleared per modal cancellation policy.
  3. *Subscription Teardown:* Event bus listeners and reactive state projections unbind in reverse
     registration order without orphan callback leakage or duplicate disposal runs.
- **Local View State Isolation:** Visual layout adjustments, panel unpinning, and accordion disclosures
  rely exclusively on UI view-state controllers; no production wiring entries are created for pure
  presentation actions.

```yaml
plan_unit_id: UIW-020
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: >-
  Production wiring enforces a single semantic handler route per product operation across all UI triggers.
  Reset and unmount sequences use declared action chaining invoking each subsystem owner exactly once,
  guaranteeing clean timer/listener teardown for Orbit and Step Rail Simple without duplicate disposal
  or orphan callbacks.
gui_related: true
gui_classification_reason: Governs UI production wiring routes, dispatch idempotency, and component teardown chaining.
depends_on: [UIW-019]
unblocks: []
acceptance_criteria:
  - Every UI trigger routes to the single canonical command handler without parallel routes.
  - Reset and teardown sequences invoke owners once in declared chain order.
  - Working activity timers and subscriptions are completely torn down on unmount.
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-plans-verify.py run-gates
risk_class: wiring_duplication_or_teardown_leak
reasoning_tier: high
context_scope: ui_wiring_rules
implementation_surfaces:
  - Plans/UI_Wiring_Rules.md
  - Plans/Wiring_Matrix.production.json
node_compile_hint:
  mode: wiring_rules_specification
  create_worknodes: false
source_lineage:
  - APR-023
  - APR-050
preserved_exact_tokens:
  - "action chaining"
  - "single semantic handler"
  - "teardown"
negative_constraints:
  - Do not create parallel command routes for identical product operations.
  - Do not allow duplicate teardown invocations across subsystem resets.
owner_hints:
  - Plans/UI_Wiring_Rules.md
```

ContractRef: ContractName:Plans/UI_Wiring_Rules.md, ContractName:Plans/Wiring_Matrix.production.json


## Terminal Research Dispatch Rules — DL-035 (2026-09-09)

The six handlerless catalog candidates are represented explicitly in `Plans/Wiring_Matrix.production.exclusions.json`, following the existing Working Notebook candidate convention. These are exact temporary candidate exclusions, not active-command exemptions. Future admission must remove each exact exclusion atomically with its command/handler registration and production wiring.

UCC-160 and WM-052 define the six terminal action candidates and their future single-owner dispatch routes. The existing UIW-019 candidate rule applies: a listed contract is not runtime registration, an unwired control is disabled with a truthful reason, and this Plans compile adds no production wiring JSON. All offered entry points use the catalog command and shared strict envelope. Menu, shortcut, card or Settings code must not write directly to a PTY, change an environment, perform remote setup, materialize missing output or flip a protection flag independently.

Immediately before an effect, the owner revalidates exact session/host/environment, source-record identity where applicable, expected revision, permissions and idempotency. View detach/move/reopen or a delayed reply cannot redirect a request to a replacement session. Input insertion must prove insert-only behavior for the exact prompt and input mode before any write; multiline/control-character or TUI ambiguity produces no effect. Protection setters route through one owner and never toggle on repeated delivery. Output continues while protected; same-session reconnect restores owner state, replacement starts unlocked, and no historical projection proves a process alive. Under DL-038, user and agent terminal input use the same protection check before a child write; agents receive an explicit blocked result. No direct or command-mediated input route may silently bypass, unlock or queue a protected write for later replay. Separate interrupt/terminate controls keep existing authority and behavior.

Open-retained-output first obtains a coherent retained artifact view with exact provenance, redaction and partial status, then uses the existing document route/OpenSubject path. Environment provenance opens an object projection and uses no fictitious document identity. Setup and replacement use existing permissions and confirmation contracts. Result projection and focus return follow the originating context; accepted dispatch and dismissal are not success. P7 progress creates no new action route, and P11 evaluation creates no user mux control.

### UIW-021 - Terminal Research Action Dispatch

```yaml
plan_unit_id: UIW-021
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: Terminal research action wiring preserves one catalog/owner dispatch path, revalidates identity
  and authorization before effects, guarantees insert-only input, and distinguishes coherent output opening
  from object inspection. Candidate status and missing native handlers remain visible; protection is an owner
  state and never a local toggle.
gui_related: true
gui_classification_reason: User-visible command routing, availability, failure and result projection.
depends_on:
- UIW-019
- UCC-160
- WM-052
unblocks: []
acceptance_criteria:
- All offered UI paths dispatch the same UCC-160 command through one owner; no direct PTY/remote/install/environment/input-protection
  bypass exists.
- Stale identity/revision, unauthorized host, unsafe prompt insertion and duplicate request cases produce no
  unauthorized effect and preserve the exact source/target context.
- Protection idempotency, output drain, same-session reconnect and replacement-unlocked behavior are tested
  through keyboard, pointer and agent input paths with accessible state and deterministic return; protected agent writes return an explicit blocked result and no child bytes, while independent interrupt/terminate controls retain existing behavior.
- Output route/OpenSubject is built from a coherent retained subject with partial/unavailable truth; environment
  inspection uses the canonical object route without extra collection.
- Before actual registration and handler/wiring evidence, controls remain truthfully unavailable. No runtime
  event, production row or native success is inferred from static Plans.
- Exactly the six handlerless UCC-160 candidates appear as exact, explained exclusions in Plans/Wiring_Matrix.production.exclusions.json
  only while candidate_not_registered. No wildcard or active-command exemption is added; each exact exclusion
  is removed atomically with command/handler admission and production wiring.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-plans-verify.py run-gates
- Plans/Automated_Testing_System.md#ATS-047 — future terminal fixtures
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
risk_class: terminal_dispatch_bypass_or_false_input_guarantee
reasoning_tier: high
context_scope: terminal_research_dispatch
implementation_surfaces:
- Plans/UI_Wiring_Rules.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
- Plans/Wiring_Matrix.production.json
- Plans/Wiring_Matrix.production.exclusions.json
node_compile_hint:
  mode: terminal_candidate_wiring_specification
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-038
- Plans/ledgers/v2/pldg-20260908-001-terminal-research-repairs/records/design_atoms.jsonl:atom-0014
- Plans/ledgers/v2/pldg-20260908-001-terminal-research-repairs/source_shards/input_scope_answer_20260909.md
- Plans/Decision_Log.md#DL-035
- Plans/ledgers/v2/pldg-20260908-001-terminal-research-repairs/records/design_atoms.jsonl:atom-0008
- Plans/ledgers/v2/pldg-20260908-001-terminal-research-repairs/records/design_atoms.jsonl:atom-0010
- Plans/ledgers/v2/pldg-20260908-001-terminal-research-repairs/records/design_atoms.jsonl:atom-0011
- Plans/ledgers/v2/pldg-20260908-001-terminal-research-repairs/records/design_atoms.jsonl:atom-0012
negative_constraints:
- No local action that bypasses a canonical command/owner.
- No implicit Enter, multiline execution, source rewrite, recreated output or last-visible-pane fallback.
- No WorkNodes, NodeSeeds, implementation or unadmitted event producer.
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-035, ContractName:Plans/Section15_MVP_Promoted_Features_Spec.md, ContractName:Plans/UI_Command_Catalog.md, ContractName:Plans/UI_Wiring_Rules.md, ContractName:Plans/Wiring_Matrix.md, ContractName:Plans/Server_System.md, ContractName:Plans/Automated_Testing_System.md

## Research Decision Review Dispatch and Resume — DL-036 (2026-09-09)

The UCC-161 lifecycle command profile is the sole dispatch route for the ACD-459 decision-review card, which DL-2624 makes a typed decision card in the decision cards panel (`Plans/Planning_Wizard.md#PWIZ-133`). Choice selection (one of the card's options, None of these, something else with its text, or Ask a question with its question) and its conditional text remain PM-managed draft updates until explicit user submission. The dispatcher routes the existing questionnaire commands using CV-328, not a card-private response store or new approval route. The panel's two UCC-161 commands, `cmd.planning_wizard.decision_cards.open` and `cmd.planning_wizard.decision_cards.accept_all_suggested`, route through their one PWIZ-133 owner. The six handlerless lifecycle candidates and the two panel candidates use exact explained temporary exclusions until real admission; production certification requires their removal together with the actual registered command, handler, typed result and wiring evidence. No active command exemption or wildcard is introduced.

A matching typed response and SP-258 durable acknowledgement control a card's displayed disposition. UI response arrival, tool output, toast, accepted dispatch or generic questionnaire submitted state cannot decide the research item. Host-derived user provenance, expected packet/item revision and idempotent request identity must agree before mutation. A replay of a committed request returns the existing result; conflicting or stale payloads do not modify the decision, inquiry or amendment. A storage failure leaves the same item recoverable and cannot advance or advertise durable approval. Accept all suggested answers writes each card's answer through this same path with route `accept_all`, bound to the cards and versions of the overview listing it names: each card needs its own durable acknowledgement, a storage failure leaves each unacknowledged card waiting and recoverable, and a replay of the same request answers no card twice.

Ask a question submits only the inquiry round: the item stays pending, the top-level owning agent routes research and returns the answer to that same item, and only that item is re-presented. Pending drafts, inquiry/answer correlation and all terminal dispositions survive resume. Reordered or republished artifacts do not re-ask terminally answered items. Dismiss, expiry, unavailable state and navigation remain questionnaire lifecycle outcomes with no fabricated decision. Opening the panel, picking a card from the overview, an agent's switch to a card and closing the panel dispatch no answer, and a resume or reload answers nothing. General questionnaire batch semantics remain unchanged.

Opening the complete packet always reuses the canonical artifact `OpenSubject` route through `cmd.nav.open_subject`, independently of the detailed card; it has no disposition effect. The card's options, None of these, something else, Ask a question and their text controls map onto the four decision responses and introduce no lifecycle button as a fifth choice; the panel's Accept all suggested answers control is not a response either. Visible statuses consume persisted text projections under F3-550; no colored status border bars or stripes and no emoji glyphs. PWIZ-027 consumes planning dispositions, and PWIZ-010 remains the separate Approve And Build gate.

### UIW-022 — Research Decision Review

```yaml
plan_unit_id: UIW-022
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: >-
  Research decision-review wiring routes shared questionnaire commands through the CV-328 profile
  and shows a card as answered only on matching durable disposition; inquiry rounds and lifecycle outcomes never
  fabricate a decision. Under DL-2624 the typed decision card's answers (PWIZ-133) use the same route, the two
  decision cards panel commands route through their one PWIZ-133 owner, Accept all suggested answers writes each
  card's answer through that same path, and opening the panel, switching cards, a reload or a resume answers nothing.
gui_related: true
gui_classification_reason: User-visible decision commands, the decision cards panel and truthful availability.
depends_on:
- UIW-019
- UCC-161
- ACD-459
- CV-328
- SP-258
- PWIZ-027
- F3-550
- PWIZ-133
- DL-2624
unblocks: []
acceptance_criteria:
- Every entry point, the overview, the detailed card and the panel's Accept all suggested answers control included,
  uses UCC-161 with exact thread/packet/item/round identity, host user provenance, currentness and shared
  idempotency. No private widget mutation or agent answer bypass exists.
- Four user responses, the typed card's chosen option and conditional required text map exactly to CV-328; invalid,
  stale and conflicting submissions have no disposition effect.
- Generic questionnaire submitted state does not imply a terminal decision; Ask a question remains pending until
  user disposition, with one correlated inquiry and same-item answer round trip.
- Disposition persistence failure, replay, dismiss, resume, reload, timeout, unavailability, panel close, card switch,
  reorder and republish fixtures preserve the same recoverable state and never re-ask answered items.
- Full artifact navigation remains openable with no decision mutation. Stored status is text only, without colored
  status border bars/stripes or emoji glyphs.
- Accept all suggested answers dispatches once from an explicit host user action, binds the cards and versions of the
  overview listing it names, writes each card's answer through the submit path with route accept_all and its own
  durable acknowledgement, and replays without answering any card twice.
- Exactly the six candidate lifecycle exclusions and the two DL-2624 panel command exclusions follow UCC-161
  removal-on-admission; no handlerless production rows or active navigation exemptions exist.
- Planning disposition does not dispatch execution; PWIZ-010 is still required.
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-plans-verify.py validate-wiring-matrix
- python3 scripts/pm-plans-verify.py run-gates
- Future native decision-review fixtures for response, identity, replay, persistence and dismissal.
risk_class: decision_authority_or_disposition_loss
reasoning_tier: high
context_scope: research_audit_decision_review
implementation_surfaces:
- Plans/UI_Wiring_Rules.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
- Plans/Wiring_Matrix.production.json
- Plans/Wiring_Matrix.production.exclusions.json
node_compile_hint:
  mode: accepted_planning_contract_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-036
- Plans/ledgers/v2/pldg-20260909-001-research-decision-review/records/design_atoms.jsonl:atom-0005
- Plans/ledgers/v2/pldg-20260909-001-research-decision-review/source_shards/decision_authority_20260909.md
- Plans/Decision_Log.md#DL-2624
- Plans/Planning_Wizard.md#PWIZ-133
negative_constraints:
- No auto-submit, auto-approval or auto-denial on dismissal, expiry or navigation.
- No agent-originated answer or client-declared user identity as decision authority.
- No fifth response, new approve/deny command family or rewrite of general questionnaire enums.
- No duplicate inquiry, disposition or amendment on replay; no re-asking an answered item.
- No answer from opening the panel, switching cards, an agent's switch, a reload or a resume.
- No execution approval, runtime implementation, WorkNodes, NodeSeeds or fabricated production wiring.
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-036, ContractName:Plans/assistant-chat-design.md#ACD-459, ContractName:Plans/Contracts_V0.md#CV-328, ContractName:Plans/storage-plan.md#SP-258, ContractName:Plans/Planning_Wizard.md#PWIZ-027, ContractName:Plans/FinalGUISpec.md#F3-550, ContractName:Plans/UI_Command_Catalog.md#UCC-161, ContractName:Plans/UI_Wiring_Rules.md#UIW-022, ContractName:Plans/Wiring_Matrix.md#WM-053, ContractName:Plans/Decision_Log.md#DL-2624, ContractName:Plans/Planning_Wizard.md#PWIZ-133


### UIW-023 - Response Projection Wiring And Truthful Proof Boundaries

```yaml
plan_unit_id: UIW-023
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: "Every production command control consumes the central response projection while its typed owner result remains separate. UI acknowledgement, receipt-shaped fixtures and declared schema references are not native handler or effect proof."
gui_related: true
gui_classification_reason: This governs visible command feedback and control wiring.
depends_on: [CV-333, UCC-164]
unblocks: []
acceptance_criteria:
  - "Use one production-root response_contract_ref and preserve each command row's owner request/result refs, normalization, state selector, disabled reasons, permissions and effect contract."
  - "Render accepted/pending, verified terminal result and recovery-required distinctly; replay cannot imply another side effect."
  - "Local actions do not invent owner-operation scope; pre-dispatch failures do not produce completion or domain events."
  - "Check both run-gates and audit-governance integration and reject schema, cross-record identity, receipt, replay and generation mismatches."
  - "Report declared global response coverage, explicit typed result refs and native proof separately; missing adapters or handlers remain unproven."
validation_surfaces: [Plans/ui_command_response_fixtures.json, tests/test_pm_ui_command_response.py, python3 scripts/pm-plans-verify.py validate-ui-command-response, python3 scripts/pm-plan-index.py validate]
risk_class: command_response_identity_or_false_completion
reasoning_tier: high
context_scope: central_command_response_bridge
implementation_surfaces: [Plans/UI_Wiring_Rules.md, Plans/Wiring_Matrix.production.json, scripts/pm-plans-verify.py]
node_compile_hint: {mode: static_command_response_contract_only, create_worknodes: false, create_nodeseeds: false}
source_lineage: [USER-PACKET-GAP-CLOSURE-20260910, Plans/Shared_Integration_Runtime.md#SIR-015]
negative_constraints:
  - No native dispatcher, owner authentication, effect execution, new command, event or physical storage-family admission is proved by static fixtures.
  - No second command outcome owner, fabricated operation scope, automatic retry of unknown effects, or governance/readiness lift.
```

ContractRef: ContractName:Plans/Contracts_V0.md#CV-333, ContractName:Plans/ui_command_response.schema.json, ContractName:Plans/Shared_Integration_Runtime.md#SIR-015

## Chat presentation teardown — 2026-09-27

### UIW-024 - Chat Presentation Teardown On Thread Switch Reset And Close

```yaml
plan_unit_id: UIW-024
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: >-
  Extending UIW-020's working activity timer teardown, a chat thread switch, reset or close releases
  every presentation resource the transcript owns for the view: the reply word-release loop, send
  flight layers, the fold height hold, the spine's observers and redraw, the card birth animation,
  and the audio context's pending cues. Releasing them invalidates only the view's callbacks: runs
  and replies continue on the server and are complete when the thread is shown again (ACD-470). Each
  resource is released exactly once and none is duplicated when the view returns.
  Amended 2026-10-29 (PM7): PC1/O2, D6/G4: teardown releases Pip rig/hover subscribers, loader clock subscriptions, lift-off copies, work panel windows and Resources sampling; stale project/thread generations cannot repaint a new target.
gui_related: true
gui_classification_reason: "Prevents stale chat presentation work after a thread switch."
split_recommended: false
depends_on: [UIW-020, ACD-470]
unblocks: []
acceptance_criteria:
  - "After a thread switch no word-release loop, flight layer, height hold or spine observer of the old view remains active."
  - "Returning to the thread does not duplicate any of them."
validation_surfaces:
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plan-index.py validate
risk_class: stale_view_resource
reasoning_tier: high
context_scope: chat_view_lifecycle
implementation_surfaces:
  - Plans/UI_Wiring_Rules.md
  - Plans/assistant-chat-design.md
node_compile_hint:
  mode: wiring_rule
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Concepts/chat-assistant-concepts/5.6 Pro/Chat updates.md (concept lineage only)"
preserved_exact_tokens:
  - "UIW-020"
negative_constraints:
  - "Do not cancel a run or reply because its view was torn down."
owner_hints:
  - Plans/UI_Wiring_Rules.md
```

ContractRef: ContractName:Plans/UI_Wiring_Rules.md#UIW-020, ContractName:Plans/assistant-chat-design.md#ACD-470

## Wand module sheet wiring — 2026-09-27

### UIW-025 - Configuration Sheet Wiring Open Is Not Start One Close Path Focus Return

```yaml
plan_unit_id: UIW-025
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: >-
  Opening a wand-module configuration sheet (FinalGUISpec F3-566) from any producer, including a
  wand row, a mode-menu sidecar, a held natural-language request, a card's change-setup action or
  another sheet, creates only local draft state; it may dispatch at most the owner's side-effect-free
  preview (for a collaboration sheet, cmd.collaboration.configure) and never starts, schedules or
  saves anything. Opening is not starting. Every control in the sheet writes a field of the draft
  that the sheet's one primary sends; only that primary commits. Every sheet has one close path:
  Cancel, the close button, Escape and a click on the scrim run the same handler, which discards the
  draft and leaves no transcript trace; where the owner defines a cancel command (Teach's
  cmd.chat.teach.cancel) that one handler dispatches it, and elsewhere closing is view state. The
  one exception is a Crew Auto sheet opened from a Crew sheet, where Cancel and Escape go back one
  step to the Crew sheet with its draft while the close button and the scrim close both. The other
  exception is a sheet whose changes apply at once (F3-566), for example the ELI5 sheet (F3-581):
  each of its controls dispatches its owner's command when chosen, so it holds no draft and has no
  primary that commits, and Done, the close button, Escape and the scrim all run its one close
  handler, which has nothing to discard. A closing
  sheet stops taking input at once, so a second activation cannot commit twice. Focus after a sheet
  closes: after a committed Start or Schedule Message, the composer's message box; after a Revert,
  the files row under that reply; after a settings-style sheet saves or closes (for example Back
  Seat Driver, Crew Auto or Memory), the wand trigger; after any other sheet, and after Cancel,
  close or Escape anywhere, the control that opened it, or the wand trigger when that control is
  gone. Focus never lands on the page body.
gui_related: true
gui_classification_reason: "Wires how wand sheets open, commit, close and return focus."
split_recommended: false
depends_on: [UCC-156, F3-566]
unblocks: [F3-568]
acceptance_criteria:
  - "Opening a sheet from any producer creates no card, Activity entry, run, schedule or saved setting."
  - "Cancel, close, Escape and the scrim run one handler per sheet."
  - "In a sheet whose changes apply at once, each control dispatches its own owner command when chosen, and Done, close, Escape and the scrim only close it."
  - "A double activation of a primary commits at most once."
  - "Focus after close follows the listed targets and never lands on the page body."
validation_surfaces:
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plan-index.py validate
risk_class: open_triggers_side_effect
reasoning_tier: high
context_scope: wand_sheet_wiring
implementation_surfaces:
  - Plans/UI_Wiring_Rules.md
  - Plans/FinalGUISpec.md
  - Plans/UI_Command_Catalog.md
node_compile_hint:
  mode: wiring_rule
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/pm56-modules-canon-20260927/DESIGN-SPEC.md (SHA-256 dc0a02e550dd2e927faa59006cecab098e7c08b4aeb2479bf62e219f9b5907de) sections 5.4, 6.7, 8.2 (G-27), 8.15"
  - "CANON-PLAN coordination item UIW-025"
preserved_exact_tokens:
  - "Opening is not starting"
  - "one close path"
  - "cmd.collaboration.configure"
  - "cmd.chat.teach.cancel"
negative_constraints:
  - "Do not start, schedule or save on opening a sheet."
  - "Do not give Cancel, close, Escape and the scrim different effects, except the one named Crew Auto step back."
  - "Do not give a sheet whose changes apply at once a draft or a committing primary."
  - "Do not leave focus on the page body."
owner_hints:
  - Plans/UI_Wiring_Rules.md
  - Plans/FinalGUISpec.md
```

ContractRef: ContractName:Plans/FinalGUISpec.md#F3-566, ContractName:Plans/FinalGUISpec.md#F3-568, ContractName:Plans/UI_Command_Catalog.md#UCC-156

## 5.6 Pro chat round wiring — 2026-10-09

### UIW-030 - A Control Slot Whose Command Changes With State Binds One Command At A Time

The composer's Send and Stop chip (FinalGUISpec F3-587) is one control slot that changes what it does with the thread's state: Send, Queue while the assistant is busy and the composer holds text, and Stop while a run is live and the composer is empty. UIW-003's one element, one command holds for it at every instant.

```yaml
plan_unit_id: UIW-030
unit_type: wiring_rule
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: >-
  A control slot whose command changes with state, such as the composer's Send and Stop chip (F3-587), binds exactly
  one registered command at any instant, chosen from the owners' projections (the run state, the composer buffer and
  the follow-up queue), never from the control's own animation or a client timer. A press dispatches the command
  bound when the press began, once. The second and later clicks of one multi-click, counted by the platform's click
  count and never by a time window, dispatch nothing, so a double-click on Send cannot stop the run it started. A
  press with nothing to send dispatches nothing, and a press while the follow-up queue is full dispatches nothing and
  shows the owner's queue_full reason; the refusal motion is presentation. Stop dispatches only cmd.chat.stop: it never
  dispatches cmd.chat.queue.remove or a queued send, so the queue stays as ACD-471 says. Opening a thread whose run is
  live binds Stop at once from the run projection, without replaying any send motion. The slot's accessible name and
  description follow the bound command, and its disabled reason is the bound command's.
gui_related: true
gui_classification_reason: "Wires the composer's Send, Queue and Stop chip to one command at a time with exact refusal behaviour."
split_recommended: false
depends_on: [UIW-003, UIW-018, UCC-168, ACD-471, F3-587]
unblocks: [WM-074]
acceptance_criteria:
  - "At every instant the Send and Stop chip binds exactly one of cmd.chat.send and cmd.chat.stop, read from the owners' projections."
  - "A double-click on Send dispatches cmd.chat.send once and never cmd.chat.stop."
  - "A press with an empty composer and no live run, or on a full queue, dispatches nothing; the full queue announces queue_full."
  - "Stop leaves every queued entry in place and sends none of them."
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: double_dispatch_or_state_morph_misbind
reasoning_tier: high
context_scope: chat_composer_commands
implementation_surfaces:
  - Plans/UI_Wiring_Rules.md
  - Plans/Wiring_Matrix.production.json
node_compile_hint:
  mode: wiring_rule
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-143"
  - "Concepts/chat-assistant-concepts/5.6 Pro/Chat updates.md, Composer chrome (concept lineage only)"
preserved_exact_tokens:
  - "queue_full"
  - "cmd.chat.send"
  - "cmd.chat.stop"
negative_constraints:
  - "Do not dispatch on the second click of a multi-click, and do not detect a double-click with a time window."
  - "Do not let Stop remove or send a queued entry."
  - "Do not choose the bound command from the control's animation state."
owner_hints:
  - Plans/UI_Wiring_Rules.md
```

ContractRef: ContractName:Plans/UI_Wiring_Rules.md#UIW-003, ContractName:Plans/UI_Command_Catalog.md#UCC-168, ContractName:Plans/assistant-chat-design.md#ACD-471, ContractName:Plans/FinalGUISpec.md#F3-587

### UIW-031 - A Read-Only Child Transcript Document Binds No Mutation And Owns Its View Resources

The subagent live transcript (assistant-chat-design ACD-485) is an editor document beside the chat, drawn by the chat's transcript renderer on a root of its own.

```yaml
plan_unit_id: UIW-031
unit_type: wiring_rule
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: >-
  A subagent's read-only live transcript document (ACD-485) is opened by cmd.agents.open_thread and binds no command
  that changes the child run or the parent thread: its controls are view state (a stretch row's toggle, Expand or
  Collapse, More details) and cmd.chat.copy_message, and its event and needs-you items render without actions. The
  document mounts its own view resources (its spine and its observers, live follow of the child's new items, and the
  stretch rows' motion) and binds none of the chat's: the chat's reply streaming, sound cues, follow-along and
  jump-to-latest never read or drive it, and nothing arriving in it plays a chat cue. Closing the document releases its
  resources exactly once and changes nothing in the child run; reopening it focuses one document and duplicates none.
  The chat's own teardown on a thread switch, reset or close (UIW-024) releases the chat's resources and never the
  document's.
gui_related: true
gui_classification_reason: "Keeps the subagent live transcript read-only and its presentation separate from the chat's."
split_recommended: false
depends_on: [UIW-024, ACD-485, UCC-188]
unblocks: [WM-073]
acceptance_criteria:
  - "No control in the subagent live transcript dispatches a command other than cmd.chat.copy_message."
  - "Items arriving in the document play no chat cue and do not move the chat's spine, follow-along or jump-to-latest."
  - "Closing the document releases its observers and live follow once, and reopening it creates one document."
validation_surfaces:
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plan-index.py validate
risk_class: read_only_surface_mutation_or_cross_bound_view
reasoning_tier: high
context_scope: chat_view_lifecycle
implementation_surfaces:
  - Plans/UI_Wiring_Rules.md
  - Plans/assistant-chat-design.md
node_compile_hint:
  mode: wiring_rule
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-147"
  - "Concepts/chat-assistant-concepts/5.6 Pro/Chat updates.md, Transcript turns: Subagent live transcripts (concept lineage only)"
preserved_exact_tokens:
  - "cmd.agents.open_thread"
  - "cmd.chat.copy_message"
negative_constraints:
  - "Do not bind a mutation command in the subagent live transcript."
  - "Do not let the chat's streaming, sound or follow-along bind to the document."
owner_hints:
  - Plans/UI_Wiring_Rules.md
```

ContractRef: ContractName:Plans/assistant-chat-design.md#ACD-485, ContractName:Plans/UI_Wiring_Rules.md#UIW-024, ContractName:Plans/UI_Command_Catalog.md#UCC-188

### UIW-026 - An Exact-Version Opener Opens That Version's Document

A control that names an exact version of a document opens that version, not a details view of it and not whatever version is newest. The controls with this command are a bound Goal's Open exact Plan · Vn and every Open plan button (DL-157, UI_Command_Catalog UCC-176).

```yaml
plan_unit_id: UIW-026
unit_type: wiring_rule
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: >-
  A control that opens a Plan document from a surface that names a version (Open exact Plan · Vn on a bound Goal,
  F3-593, and every Open plan button: the Plan card's action row, a Build-started or Plan-revised receipt and a build
  schedule's row, F3-606) binds the command that opens that version's document, cmd.chat.plan.open_version, and never
  a details or lineage route such as cmd.chat.plan.open_details. It dispatches the exact identity its surface shows
  (the card's, the receipt's or the schedule's version; the GoalPlanBinding's assistant_plan_id, plan_version and
  plan_hash), never a "current" alias resolved at press time. The route opens the Plan's own tab while
  that version is the Plan's version and the version's retained read-only document once a later version exists; it
  never substitutes a newer version, and a version that cannot be resolved opens nothing and states why. The label's
  version and the dispatched version are the same value, so a control drawn for Vn cannot open another version.
gui_related: true
gui_classification_reason: "Keeps a version-exact opener bound to the version it names and to the document, not its details."
split_recommended: false
depends_on: [UCC-176, UIW-013, DL-157]
unblocks: [WM-065]
acceptance_criteria:
  - "Open exact Plan · Vn dispatches cmd.chat.plan.open_version with the plan_version shown in its label, never cmd.chat.plan.open_details."
  - "Open plan on a Build-started receipt for V1 opens V1's retained document after the Plan is revised to V2, and Open plan on the V2 card opens the Plan's tab."
  - "With a later Plan version present, the control still opens Vn's retained document."
  - "An unresolvable version opens nothing and shows its reason."
validation_surfaces:
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plan-index.py validate
risk_class: version_exact_opener_drift
reasoning_tier: medium
context_scope: goal_bound_plan_open_20261009
implementation_surfaces:
  - Plans/UI_Wiring_Rules.md
  - Plans/Wiring_Matrix.production.json
node_compile_hint:
  mode: wiring_rule
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-157"
  - "Concepts/chat-assistant-concepts/5.6 Pro/Chat updates.md (concept lineage only)"
preserved_exact_tokens:
  - "cmd.chat.plan.open_version"
  - "Open exact Plan · Vn"
negative_constraints:
  - "Do not bind a version-exact opener to a details or lineage route."
  - "Do not resolve a version-exact opener to the newest version at press time."
owner_hints:
  - Plans/UI_Wiring_Rules.md
```

ContractRef: ContractName:Plans/UI_Command_Catalog.md#UCC-176, ContractName:Plans/UI_Wiring_Rules.md#UIW-013, ContractName:Plans/Decision_Log.md#DL-157


## DL-180 to DL-183 — Wiring Rules For The Universal Panels And The Terminal Tab (2026-10-09)

Jared's home redesign (`Plans/Decision_Log.md#DL-180` to `#DL-183`) replaces Home's four fixed editor panels, its singleton dashboard, its movable chat and its docked terminal sections with one universal panel system, and makes the terminal one session per tab. This addendum gives the rules the wiring follows. UIW-040 is the closed census of Home controls and supersedes the fixed-zone rows of the 2026-08-04 Home rules and of UIW-010's amendments; UIW-041 says how a tab is opened, kept, closed, reopened, moved and pinned and what each step emits; UIW-042 is the closed census of controls inside a terminal tab. The one wiring row per control is `Plans/Wiring_Matrix.md#WM-090` and `#WM-091`; the command ids are `Plans/UI_Command_Catalog.md#UCC-200` to `#UCC-203`. UIW-010 and UIW-012 are amended in place: the census rule and the transaction rule stand, the chat no longer re-seats inside the window, and the terminal caps and Collapse Bottom Terminal leave the census. This addendum does not edit UIW-026 to UIW-031.

Amended 2026-10-10 (DL-186, DL-187): Jared's answers of 2026-10-10 add to the censuses. UIW-040 gains the dashboard tab's controls (Add widget, the Board menu with Start from, presets, Tidy, Reset widgets, Rename and Delete dashboard, the Undo notice, an Agents card), the "+" menu's SSH hosts row and New dashboard, the launcher's sub-row links, the Debug Console's session sub-tabs and the chat header's Keep the chat open in narrow windows, and the rail's Chat entry works on every page. UIW-041 says how a custom dashboard is renamed, deleted and forgotten. UIW-042 gains Mute notifications, a notification's click and the notification permission notice.

### UIW-040 - The Home Census: One Closed List Of Home Controls

The Home census is this closed list. A control not on it has no wiring row and is a census failure; a control on it has exactly one row in WM-090's tables.

```yaml
plan_unit_id: UIW-040
unit_type: wiring_rule
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: >-
  The Home census is a closed list, and every control on it resolves to exactly one wiring row in
  WM-090's tables: a production entry, a typed local action or a view-local disposition. The tab
  strip of every panel: a tab (activate, its close target, middle click, Delete, double click to
  keep, Alt+click, drag within the strip, drag to another strip, drag to a panel edge or the
  centre's outer edge, drop on "+N", tear-off), a double click on the strip's empty space, the "+"
  button, the "+N" button, and the tab menu (Close, Close others, Close to the right, Keep open, Pin
  or Unpin, Rename..., Move to new panel, Move to panel, Split right with this tab, Split down with
  this tab). The "+" menu: its filter field, the Terminal row with each shell profile and SSH host,
  Browser with its recent addresses, File... with its three recent files, Dashboard with its boards,
  Plan or document..., Artifact..., the Output, Problems, Ports, Debug Console row with its submenu,
  Split right, Split down and Reopen closed tab, each item's body (a new tab in this panel) and its
  trailing cell, Alt+click or Alt+Enter (a new panel). Quick Open. The empty-panel launcher's rows,
  each row's body (a new tab in this panel) and its trailing cell, Alt+click or Alt+Enter (a new
  panel), its five recent files and its hint. The "+N" list and the every-tab list (a row, its close
  target, the search field). A panel's grip and Move panel, its dividers (drag, double click, the
  divider keys), and its panel menu (Split right, Split down, Maximize or Restore panels, Collapse
  to tabs or Expand, Lock or Unlock panel, Show all tabs in this panel, Layouts with the named and
  saved layouts, Save this layout... and Restore home layout, Close other tabs, Close panel). The
  title bar's Home options menu (F3-502: the named and saved layouts, Show or Hide the chat, Pop out
  the chat or Dock the chat back, Keep the chat open in narrow windows, Save this layout..., Restore
  home layout, Run Onboarding Again, formerly Run setup wizard) and Settings' Restore home layout row. The chat column: the
  activity bar's Chat toggle, its inner edge (width), its header menu's Pop out, the popped-out
  window's Dock back and the 32 px edge strip of a narrow window. The narrow switcher. The Home keys
  of the keyboard map in `Plans/FinalGUISpec.md#F3-635` and `Plans/UI_Command_Catalog.md#UCC-200`
  (the rows of WM-090's Keys table) with the web-client mapping (Ctrl+T, Ctrl+W, Ctrl+Shift+T and
  Ctrl+Tab answered as Alt+T, Alt+W, Alt+Shift+T and Alt+` in a browser). Retired, with no row: the
  four editor panels' grab, close, pop-out, Open Browser and resizers; Open Panel and Open Browser
  in Panel with Panel 1 to Panel 4; File Manager's Open in Panel 1 to 4; the host drop targets, the
  dock track and the floating corner resizer; the dashboard's grab, pop-out and resizer; the chat's
  grab; the terminal sections (grab, bottom toggle, new section, split pane, move workgroup,
  resizer); and Collapse Bottom Terminal. A disabled control projects its owner's reason (UCC-200)
  and dispatches nothing. Amended 2026-10-10 (DL-186, DL-187): the list adds the "+" menu's SSH
  hosts row with its hosts and the Dashboard sub-row's custom dashboards and New dashboard; the
  empty-panel launcher's sub-row links (a shell, a host, a recent address, a recent file, a board,
  New dashboard); the Terminal row lists installed shells. A dashboard tab: its header row (Add
  widget with its list, Board, Maximize or Restore), the Board menu (Dashboards with each dashboard
  and New dashboard; This dashboard with Range, Scope, Start from and its sets, Save as preset...,
  Tidy and Reset widgets; Live readings; and on a custom dashboard only Rename dashboard... and
  Delete dashboard... with its confirm), Start from's Your presets (Save this dashboard as a
  preset..., Start from this preset, Rename preset..., Delete preset... with its confirm), the Undo
  notice after Start from, the empty board's Add widget and Start from..., a widget card's Details
  (its gestures, size picker and menus are the Usage board's own controls), and on Agents the Show
  filters and each agent's card. The Debug Console's session sub-tabs. The chat header's Keep the
  chat open in narrow windows beside the Home options menu's, both the typed local action
  ui.chat_column.keep_open, and the activity bar's Chat on every page. The Undo in the notice that
  follows Start from maps to its WM-090 row, home.dashboard_tab.undo_start_from: one
  cmd.widget.reset_layout with restore_revision (UCC-200), so the census has no open item (amended
  2026-10-10, lead ruling; it read: The Undo after Start from has a WM-090 row with no id until the
  lead rules on its id; it is the census's one open item; and before that, amended 2026-10-10,
  DL-186: The Undo after Start from has no wiring row until the lead rules on its id).
  ui.chat_column.pin_history is a typed local action (view state); its value is saved in the v2
  record's chat column as history_pinned, with no workspace.layout_changed event, revision advance
  or receipt, like ui.workspace_layout.maximize. WM-090 lists it as a typed local action with no
  production entry; ACD-500 owns the control. The census reports unresolved_count=0 (amended
  2026-10-10, lead ruling: the Undo after Start from has its id; it read: The census reports
  unresolved_count=1, the Undo's missing id, until the lead rules, and 0 after; and before that,
  amended 2026-10-10, DL-186: The census reports unresolved_count=0). This census supersedes the
  fixed-zone rows that UIW-010's amendments and the 2026-08-04 Home rules list. The census includes
  F3-632's Back and equivalent level-navigation keys in + pickers, launcher pickers, Move panel,
  Layouts, Move to panel, Show all tabs and kind submenus. They resolve to ui.panel_tab.picker_back,
  a typed local navigation action with no production entry, Settings write, receipt or event; final
  row selection alone uses its existing command. F3-647 owns drawing, F3-635 keys, and the exact
  controls are listed in pm7_control_bindings.json.
gui_related: true
gui_classification_reason: "The closed list of visible Home controls that the wiring must cover, one row each."
split_recommended: false
depends_on: [DL-180, DL-186, DL-187, UIW-010, UIW-012, UCC-200, UCC-203, F3-502, F3-630, F3-631, F3-632, F3-633, F3-636, F3-637, F3-638]
unblocks: [ATS-075]
acceptance_criteria:
  - "Every control on the list maps to exactly one WM-090 row, and every home.* production entry maps to a control on the list; every row names its id, the Undo after Start from's being home.dashboard_tab.undo_start_from, and the census reports unresolved_count=0 (amended 2026-10-10, lead ruling; it read: every row but the Undo after Start from's names its id, and the census reports unresolved_count=1 (that Undo's id) until the lead rules, and 0 after; and before that, amended 2026-10-10, DL-186: Every control on the list maps to exactly one WM-090 row, and every home.* production entry maps to a control on the list: the census reports unresolved_count=0.)"
  - "The History list pin has exactly one WM-090 row for ui.chat_column.pin_history; history_pinned is saved as view state with no workspace.layout_changed event, revision advance or receipt, and no pending exception remains."
  - "No row exists for a retired control on the list's retired part, and Plans/PMConcept7_Home_Workspace_Control_Reconciliation.json records those rows as retired."
  - "A disabled control (for example Split right when the centre is too narrow to split, Reopen closed tab when no tab has been closed) shows its owner's reason and dispatches nothing."
  - "Every key label on the list shows the key that works where the app runs; a browser shows Alt+T, Alt+W, Alt+Shift+T and Alt+` for the four browser-owned chords."
  - "Every dashboard tab control, the SSH hosts row and its hosts, New dashboard, each launcher sub-row link, the Debug Console's sub-tabs, both Keep the chat open in narrow windows items and the Undo after Start from map to exactly one WM-090 row, and no item is open (amended 2026-10-10, lead ruling; it read: Every dashboard tab control, the SSH hosts row and its hosts, New dashboard, each launcher sub-row link, the Debug Console's sub-tabs and both Keep the chat open in narrow windows items map to exactly one WM-090 row; the Undo after Start from is reported as the one open item until the lead rules on its id)."
  - "Rename dashboard... and Delete dashboard... appear only on a custom dashboard; Home, Metrics, Monitoring and Agents show neither."
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plan-index.py validate
risk_class: home_panels_terminal_redesign_drift
reasoning_tier: high
context_scope: home_panels_terminal
implementation_surfaces:
  - Plans/UI_Wiring_Rules.md
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
  - Plans/PMConcept7_Home_Workspace_Control_Reconciliation.json
node_compile_hint:
  mode: wiring_rule
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-180"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/DECISIONS.md (SHA-256 0d2b45466c91734e15fd8659e9a8e3b17b70d92be785421e57e084dc8daf6b64)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/panels-CONTRACT-v1-778c8494e6.md (SHA-256 aa16fc080f44f6824b0ef32a2b568bfcae81277b6962caaba1b441015d68dae9; sections 6 to 9; concept lineage only)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/plans-home-audit.md (SHA-256 f8e65fd64028014e3ee9bebf68594356d40eb5c831975645da6a3406cef2e3e8; section 6.2)"
  - "Plans/Decision_Log.md#DL-186"
  - "Plans/Decision_Log.md#DL-187"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/followup/panels-NUMBERS-339203bd76.md, SHA-256 2e2c2a95819842cd5cbcc108ed302460ddea3ed0a98be7dfe4f1b78507660ce6 (the \"+\" menu, the launcher links, the Debug Console sub-tabs, the rail's Chat entry; concept lineage only)"
preserved_exact_tokens:
  - "Rename dashboard..."
  - "Delete dashboard..."
  - "New dashboard"
  - "unresolved_count"
  - "Collapse Bottom Terminal"
  - "Restore home layout"
  - "Keep the chat open in narrow windows"
negative_constraints:
  - "Do not wire a control that is not on the list, or leave a control on the list without a row."
  - "Do not keep a row for a fixed editor panel, a dock or floating host, a terminal section, a chat grab or Collapse Bottom Terminal."
stale_retired_dispositions:
  - "Amended 2026-10-10 (lead ruling L9, corrected to view state with no event): Saves History pin as view state with no layout event, revision advance or receipt."
  - "Amended 2026-10-10 (lead ruling L9): Replaces the pending History pin exception with ui.chat_column.pin_history in the closed census."
  - "Amended 2026-10-10 (DL-186, DL-187): adds the dashboard tab's controls, SSH hosts, New dashboard, the launcher's sub-row links, the Debug Console's sub-tabs, the chat header's Keep the chat open in narrow windows and the rail's Chat entry on every page; the Undo after Start from waits for the lead's ruling."
  - "Amended 2026-10-10 (lead ruling on the Undo after Start from): the Undo maps to home.dashboard_tab.undo_start_from (cmd.widget.reset_layout with restore_revision), and the census reports unresolved_count=0."
  - "Superseded 2026-10-09 (DL-180): the fixed-zone census rows of the 2026-08-04 Home rules and UIW-010's 2026-08-13 amendments (Panel 1 to Panel 4, Chat and Dashboard Pop Out, the floating corner and dock track resizers, terminal add and split leaves, terminal caps, Collapse Bottom Terminal)."
owner_hints:
  - Plans/UI_Wiring_Rules.md
  - Plans/Wiring_Matrix.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-180, ContractName:Plans/Wiring_Matrix.md#WM-090, ContractName:Plans/UI_Command_Catalog.md#UCC-200, ContractName:Plans/FinalGUISpec.md#F3-630

### UIW-041 - Tab Lifecycle: Open, Keep, Close, Reopen, Move And Pin

Every tab of every kind goes through the same steps, and each step that changes the layout is one commit with one event. This supersedes the editor-only tab lifecycle and the fixed-panel open targets (Panel 1 to Panel 4).

```yaml
plan_unit_id: UIW-041
unit_type: wiring_rule
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: >-
  Every open goes through the one opening module (F3-634) with CV-360's placement fields. One id is one tab: an id
  already open anywhere is revealed where it is (activated, pulled out of "+N", its folded panel expanded), never
  opened twice and never moved, and a reveal returns its receipt and emits nothing. An open that adds a tab is one
  commit that emits workspace.layout_changed once. A file reference a person single-clicks opens the panel's one
  preview tab, and the next single click replaces it in one commit; a double click, the first edit
  (cmd.panel_tab.keep, dispatched once) or dragging the tab (the same cmd.panel_tab.move commit) keeps it. Quick Open
  with Enter and the "+" menu's recent files open kept tabs. What a person opens takes focus; what an agent opens by
  itself lands as a background tab with the hollow-square mark and a polite announcement, opens kept, never takes
  keyboard focus and never changes the active tab of a panel the person is typing in. Closing is cmd.panel_tab.close
  after the kind's close check: a tab with unsaved work or a running terminal asks inline first and stays open if the
  person keeps it; Close others and Close to the right are one commit over a set of the panel's unpinned tabs, and a
  tab whose check declines stays open while the rest close. Closing the last tab of a panel closes the panel and its
  neighbour takes the space, unless it is the only panel in the centre or locked, which then shows the empty-panel
  launcher. A closed tab goes onto the layout record's bounded closed-tab stack (SP-330); cmd.panel_tab.reopen_closed
  reopens the newest one in its former panel when that panel still exists, else by the placement rule, and a terminal
  comes back as a new session in the same folder and profile (SMPFS-180). A move (cmd.panel_tab.move: reorder, another
  panel, a panel edge, "+N", the tab menu, the keys) is one commit on a changed release, never changes the tab's
  domain identity (its file, session, board or browser session), and leaves the tab in exactly one panel; moving the
  last tab out of a panel follows the last-tab rule. Pin and Unpin are in the tab menu only; pinned tabs sit first and
  never hide. Rename sets a user label; an empty label restores the kind's. Every committed step emits
  workspace.layout_changed once with its v2 payload (CV-361) and writes pm.home_workspace_layout.v2 once (SP-330);
  activating a tab is ui.panel_tab.activate with no receipt and no event; a cancelled, unchanged or failed step emits
  nothing and puts the layout back.
  Amended 2026-10-10 (DL-186, D35; DL-187, D33): a custom dashboard follows the same steps. New dashboard (and Ctrl+T
  or a split in a dashboard panel) adds a new, empty custom dashboard tab in one commit; Rename dashboard... and
  renaming its tab are the one cmd.panel_tab.rename, which renames the dashboard too, and clearing the label gives
  back "Dashboard <n>"; Delete dashboard..., after its confirm, is the one cmd.panel_tab.close, after which the
  dashboard leaves the reopen list and its board and name are forgotten. Closing a custom dashboard's tab in any other
  way keeps its board while it can be reopened; when it leaves the closed-tab stack and is not open as a tab, its
  board is forgotten, with no command (WS-030). The built-in dashboards keep their boards and are never deleted. The
  Debug Console is one tab, debug-console: opening or revealing it shows the session asked for in its sub-tabs, and an
  older debug-console:<session> id folds into it wherever it appears (an open, a restore or Reopen closed tab).
gui_related: true
gui_classification_reason: "The visible life of a tab: how it opens, becomes kept, closes, comes back, moves and pins."
split_recommended: false
depends_on: [DL-180, DL-181, DL-186, DL-187, UIW-012, UIW-040, UCC-200, F3-630, F3-631, F3-634, F3-638, CV-360, CV-361, SP-330, SMPFS-180]
unblocks: [ATS-075]
acceptance_criteria:
  - "Opening an id that is already open anywhere activates it where it is, emits no workspace.layout_changed and opens no second tab."
  - "A single click on a file reference replaces the panel's preview tab in one commit; a double click, the first edit or a drag keeps it, and a panel never holds two preview tabs."
  - "An agent's open lands in the background with the hollow-square mark and an announcement, and focus and the active tab of the panel the person is typing in do not change."
  - "Close others closes the panel's unpinned tabs in one commit; a tab whose close check declines stays open."
  - "Closing the last tab closes the panel unless it is the only centre panel or locked; then the empty-panel launcher shows."
  - "Reopen closed tab restores the newest closed tab; a reopened terminal is a new session in the same folder and profile and says so."
  - "Every committed step emits exactly one workspace.layout_changed; activation, a reveal, a cancelled or failed step emit none."
  - "Deleting a custom dashboard is one cmd.panel_tab.close after its confirm and forgets its board and name; a closed custom dashboard reopens with its board while it is on the closed-tab stack and is forgotten when it leaves it unless it is open; a built-in dashboard is never deleted."
  - "An older debug-console:<session> id opens, restores or reopens as the one debug-console tab with that session shown, never as a second tab."
validation_surfaces:
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plan-index.py validate
risk_class: home_panels_terminal_redesign_drift
reasoning_tier: high
context_scope: home_panels_terminal
implementation_surfaces:
  - Plans/UI_Wiring_Rules.md
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
node_compile_hint:
  mode: wiring_rule
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-180"
  - "Plans/Decision_Log.md#DL-181"
  - "Plans/Decision_Log.md#DL-186"
  - "Plans/Decision_Log.md#DL-187"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/DECISIONS.md (SHA-256 0d2b45466c91734e15fd8659e9a8e3b17b70d92be785421e57e084dc8daf6b64)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/panels-CONTRACT-v1-778c8494e6.md (SHA-256 aa16fc080f44f6824b0ef32a2b568bfcae81277b6962caaba1b441015d68dae9; sections 6 to 9; concept lineage only)"
preserved_exact_tokens:
  - "debug-console"
  - "cmd.panel_tab.keep"
  - "cmd.panel_tab.close"
  - "cmd.panel_tab.reopen_closed"
  - "cmd.panel_tab.move"
  - "ui.panel_tab.activate"
  - "workspace.layout_changed"
  - "pm.home_workspace_layout.v2"
negative_constraints:
  - "Do not open a second tab for an id that is already open, and do not move a tab to reveal it."
  - "Do not let an agent's open take keyboard focus or change the active tab of a panel the person is typing in."
  - "Do not end a terminal session or drop unsaved work without the kind's close check."
  - "Do not emit workspace.layout_changed for a reveal, an activation, or a cancelled, unchanged or failed step."
stale_retired_dispositions:
  - "Superseded 2026-10-09 (DL-180): the editor-only tab lifecycle of catalog.editor_close_tab (cmd.editor.close_tab is now an alias of cmd.panel_tab.close, which serves tabs of every kind) and the fixed-panel open targets Panel 1 to Panel 4."
  - "Amended 2026-10-10 (DL-186, D35; DL-187, D33): custom dashboards are made, renamed and deleted through the tab commands and forgotten when they leave the closed-tab stack; the Debug Console is one debug-console tab into which older per-session ids fold."
owner_hints:
  - Plans/UI_Wiring_Rules.md
  - Plans/Wiring_Matrix.md
```

ContractRef: ContractName:Plans/FinalGUISpec.md#F3-634, ContractName:Plans/UI_Command_Catalog.md#UCC-200, ContractName:Plans/Contracts_V0.md#CV-361, ContractName:Plans/storage-plan.md#SP-330

### UIW-042 - The Terminal Tab Census

The controls inside a terminal tab are this closed list. Its tab in the strip is a Home control (UIW-040).

```yaml
plan_unit_id: UIW-042
unit_type: wiring_rule
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: >-
  The terminal tab's census is a closed list, and every control on it resolves to exactly one wiring row
  in WM-091's tables. The header row: Find, Split, Maximize or Restore, and More. The More menu in the
  revised terminal SPEC's order: New terminal with each shell profile and SSH host, Split down,
  Appearance..., Text size (Bigger, Smaller, Reset), Copy mode, Quick select, Select all, Clear, Clear
  scrollback, Plain-text buffer, Agent input (Ask each time, and one row per agent allowed in this
  terminal, each of which revokes), Send signal (Interrupt, Terminate, Kill) and Restart session. The
  screen's context menu: Open in editor or Open link, Copy path or Copy link, Copy, Paste, Select all,
  Find, Clear. The command-mark menu: its header row (the command, its state, duration and who typed it),
  Copy command, Copy output, Rerun, Insert command, Open output in an editor tab, Select output; and the
  sticky command header. The find bar, copy mode and quick select with their keys; links (a plain click
  selects, Ctrl+click or Cmd+click opens a file reference in the panel's preview tab, Ctrl+double-click
  keeps it, Ctrl+Alt+click opens it in a new panel, a URL opens a Browser tab). The agent rows: Driving
  (Take over, Interrupt, Stop), Paused after a take-over (Hand back, Stop <agent>), Permission (Allow
  once, Allow in this terminal, Deny), Secret input (Type it), and a person's keystroke in a terminal an
  agent is driving. The Session ended row (Restart, Close tab) and Enter in an ended terminal; the
  close-a-running-terminal row (Close terminal, Keep it open); the restored notice and the notice that
  saved scrollback could not load. The Customize screen (F3-650): the This terminal or All terminals
  switch, the scheme list and its search, each field of F3-642 (scheme, font family, size, weight, line
  height, letter spacing, ligatures, cursor shape, blink and trail, background, padding, minimum contrast,
  effects), Import scheme... and, in Retro, Degauss. A refused image has no control: the program gets
  SMPFS-181's fixed reply. Not on the list, and never wired: a split inside a terminal, a section,
  workgroup or sub-tab control, a terminal pop-out, the per-tab role setting and any AI control in the
  terminal (Explain What Commands Do leaves for the chat's Teacher). Amended 2026-10-10 (DL-187; D34, D38,
  D39): New terminal lists every installed shell, then an SSH hosts submenu with each host; Mute
  notifications sits in the More menu between Agent input and Send signal and at the end of the tab's menu
  after a hairline (absent where the platform has no system notifications); a click on a system
  notification a program raised; the notification permission notice (Allow, Mute this terminal, Not now).
  Not on the list: any control that gives a terminal tab a colour or icon (D34).
gui_related: true
gui_classification_reason: "The closed list of visible controls inside a terminal tab that the wiring must cover, one row each."
split_recommended: false
depends_on: [DL-181, DL-182, DL-183, DL-187, UIW-040, UCC-201, F3-640, F3-641, F3-642, F3-645, F3-646, SMPFS-180, SMPFS-181, SMPFS-182]
unblocks: [ATS-076]
acceptance_criteria:
  - "Every control on the list maps to exactly one WM-091 row, and every terminal.* production entry maps to a control on the list."
  - "The Permission row offers exactly Allow once, Allow in this terminal and Deny."
  - "No control on a terminal tab splits inside the terminal, moves a section or workgroup, pops the terminal out or asks an AI to explain a command."
  - "A plain click on a link only selects text."
  - "Mute notifications in the More menu and the tab menu, a notification's click and the permission notice's three answers each map to one WM-091 row, and no control sets a terminal tab's colour or icon."
validation_surfaces:
  - python3 scripts/pm-plans-verify.py validate-wiring-matrix
  - python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
  - python3 scripts/pm-plan-index.py validate
risk_class: home_panels_terminal_redesign_drift
reasoning_tier: high
context_scope: home_panels_terminal
implementation_surfaces:
  - Plans/UI_Wiring_Rules.md
  - Plans/Wiring_Matrix.md
  - Plans/Wiring_Matrix.production.json
node_compile_hint:
  mode: wiring_rule
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-181"
  - "Plans/Decision_Log.md#DL-182"
  - "Plans/Decision_Log.md#DL-183"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/DECISIONS.md (SHA-256 0d2b45466c91734e15fd8659e9a8e3b17b70d92be785421e57e084dc8daf6b64)"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/terminal-SPEC-ac63b1f467.md (SHA-256 4e3b5aabb4e41fed43d338a1b8c852b752b5860277f2058332575ba3953dbc8b; sections 1 to 3 and 8; concept lineage only)"
  - "Plans/Decision_Log.md#DL-187"
  - "/mnt/Cursor/PuppetMaster-Evidence/scratch/home-panels-terminal-20261009/canon-inputs/followup/terminal-SPEC-01c5e78c42.md, SHA-256 a0723f6663990723fc8bd879610c8dedcf2ef6b19a467a2d5c1e1c6d183aabfc (sections 1 and 2; concept lineage only)"
preserved_exact_tokens:
  - "Mute notifications"
  - "Allow in this terminal"
  - "Keep it open"
  - "Open output in an editor tab"
  - "Restart session"
negative_constraints:
  - "Do not wire a terminal control that is not on the list, or leave a control on the list without a row."
  - "Do not add an AI control, a split inside a terminal, a section, a workgroup, a sub-tab or a terminal pop-out."
stale_retired_dispositions:
  - "Superseded 2026-10-09 (DL-181): the terminal add and split leaves, the four-section and four-pane cap states and the bottom terminal rows of the earlier Home census."
  - "Amended 2026-10-10 (DL-187; D34, D38, D39): adds Mute notifications, a notification's click, the permission notice and the installed shells and SSH hosts under New terminal; no tab colour or icon control."
owner_hints:
  - Plans/UI_Wiring_Rules.md
  - Plans/Wiring_Matrix.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-181, ContractName:Plans/Wiring_Matrix.md#WM-091, ContractName:Plans/UI_Command_Catalog.md#UCC-201, ContractName:Plans/FinalGUISpec.md#F3-640

### UIW-043 - Appearance And Shell Control Census

```yaml
plan_unit_id: UIW-043
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: |-
  Plans/pm7_control_bindings.json is the finite appearance and shell producer census, extending UIW-040 through UIW-042. Each row names the visible control, owner unit, setting/field payload, exact command path or typed local action/non-dispatch disposition, and the corresponding production entry or reason it has none. Each admitted editor setting and every retained customizer field has its own row; aliases and view-local affordances never become invented cmd.* ids. Plans/Wiring_Matrix.production.json remains the runtime command wiring inventory; a producer binding can reuse its canonical command entry only when the census names that entry and exact argument mapping. Its schema is not relaxed for local controls: local exclusions are explicit in the census and the production exclusions notes. Required evidence includes the rendered pointer/keyboard path, projected availability and disabled reason, request/result, readback, receipt/event delta, focus and accessible names. Static source declarations certify neither native handlers nor the complete rendered census. Every PM7 control must be classified, including Settings entry/scope/reset, token color channels/hex/reset, preview/sample actions, wallpaper keys/default, notifications, DnD and each resize surface. Demo-only controls and preview harnesses are outside the product census. Composite quick-set rows reference the one exact field/value patch in Plans/appearance_quick_sets.json, list only its affected setting ids in either scope, and adapt it atomically to the existing writer. Reset/restore-default operations have an explicit exact id set distinct from value patches. A binding cannot substitute all editor or terminal fields for a smaller quick set. The round-3 bezel/background/mask fields and saved terminal preset controls are now enumerated. Local library actions explicitly declare their SP-331-only persistence; picker Back explicitly declares no persistence. Terminal round 5 (DL-213) retires the Flicker Amount bindings and narrows Bell to Follow look and Off; the consistency pass (DL-214) adds no binding, command or stored state. F6 (DL-222) adds no binding, command, production entry or stored state. The page-change hold and a Customize pick's acknowledgement order are ACD-475's; this census adds no row for them. The two bell Continue controls are separate local census rows forwarding the original prompt's own typed action. Setup retains PWIZ-021/UCC-106's ui.onboarding.start and closed pm.product_onboarding.action_request.v2 resume context; Guided Tour retains PWIZ-023's ui.guided_tour.resume and pm.guided_tour.action_request.v3 session/checkpoint/currentness context. They create no command, event or new action id. Amended 2026-10-17 (DL-228): the census classifies every PM7 appearance and shell control and every Settings control another surface hosts (SSYS-043, SSYS-044, the Usage-hosted rows included). Usage page controls that host no Settings row are classified by UCC-147's PM7 producer census, as view_only or their existing command, and the left rail's local controls (the Owner dropdown, the publish fold, the More tray, the Jujutsu head buttons, strip keys) by F3-618 to F3-625, which add no command, action or wiring row; neither needs a row here. The earlier "every PM7 control" reads with those two owners. ui.settings.nier_editor.open, ui.settings.nier_editor.close and ui.settings.nier_editor.replay remain presentation-only; nier.editor.open is the Adjust binding. No manager_id, route, detail id, command, new part or event is added. shell.nier.mode, tour.nier.mode and onboarding.nier.mode are retired non_dispatch census tombstones with no action, setting or production writer. Family controls bind the existing theme pair, and the retained editor parts/background use the same live writer (Q22). PM7 B1/B2/B6, S5, D5/G4: shell census includes each project row/shortcut, Pip entry/editor control, work status item and all three panel tabs; WM-097 and pm7_control_bindings.json bind every command/local disposition. Decorative mark/loader are not controls. Amended Q22, Jared 2026-10-30 (DL-257): the fifth NieR family supersedes independent-override wording; SSYS-043 owns migration and retained Adjust controls. QA round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Q1/Q2: onboarding sound defaults on under general.interaction.sound-effects, through the existing one player and trusted-gesture gate. Until the Settings owner supplies the applicable sound preference, retain the factory-on or current effective choice rather than muting on every refresh. An explicit readable Project value wins when it binds; a genuinely refused bound write remains refused. An unavailable Settings projection never fabricates a saved value or authorizes a write. DL-259, Jared 2026-10-31: ELI5: the wizard bar and Guided Tour bar expose the same Settings-resolved general.interaction.mode through the Settings owner, with values ELI5 and Expert, labels Plain English and Expert, and default ELI5. Both bars reflect the same effective state. Every opened onboarding question tip and prose help section has useful Plain English and technical versions, including FileSafe, service differences, storage, remote access and AI/auth choices, assuming no coding experience. Screen copy, control labels, exact fingerprints, paths and receipt data stay single; dual copy is limited to tips/help (DL-126). A mode change updates an open tip without rewriting a chat reply. Existing cmd.settings.transaction.preview/apply owns the preference; ui.guided_tour.toggle_eli5 is a compatibility local adapter to that shared preference, not a tour-only setting or chat ELI5 command. The predecessor tour_narration_only tag is retired. D6 A: the human signs in on the initiating active device while the AI/tool runs on the selected execution host. Official tool sign-ins and private account roots stay with that tool on that host; direct API keys are held by Puppet Master’s secure credential store on that host. Onboarding, Settings, model selection and Usage share stable account/profile/host/environment references, never provider-name booleans or copied secrets. Protected returns are bound to the exact operation, initiating Client/session/generation and execution host. Changing account, host or route invalidates stale validation; another account of the same provider has a distinct identity.
gui_related: true
gui_classification_reason: Appearance And Shell Control Census.
split_recommended: false
depends_on: []
unblocks: []
acceptance_criteria:
- No new visible product control lacks a census row and exact owner/action route.
- The census validates against its schema and references only existing inventory ids, catalog commands and production
  rows.
- 'QA round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Q1/Q2: onboarding sound defaults on under general.interaction.sound-effects,
  through the existing one player and trusted-gesture gate. Until the Settings owner supplies the applicable sound
  preference, retain the factory-on or current effective choice rather than muting on every refresh. An explicit readable
  Project value wins when it binds; a genuinely refused bound write remains refused. An unavailable Settings projection
  never fabricates a saved value or authorizes a write.'
- 'DL-259, Jared 2026-10-31: ELI5: the wizard bar and Guided Tour bar expose the same Settings-resolved general.interaction.mode
  through the Settings owner, with values ELI5 and Expert, labels Plain English and Expert, and default ELI5. Both
  bars reflect the same effective state. Every opened onboarding question tip and prose help section has useful Plain
  English and technical versions, including FileSafe, service differences, storage, remote access and AI/auth choices,
  assuming no coding experience. Screen copy, control labels, exact fingerprints, paths and receipt data stay single;
  dual copy is limited to tips/help (DL-126). A mode change updates an open tip without rewriting a chat reply. Existing
  cmd.settings.transaction.preview/apply owns the preference; ui.guided_tour.toggle_eli5 is a compatibility local
  adapter to that shared preference, not a tour-only setting or chat ELI5 command. The predecessor tour_narration_only
  tag is retired. D6 A: the human signs in on the initiating active device while the AI/tool runs on the selected
  execution host. Official tool sign-ins and private account roots stay with that tool on that host; direct API keys
  are held by Puppet Master’s secure credential store on that host. Onboarding, Settings, model selection and Usage
  share stable account/profile/host/environment references, never provider-name booleans or copied secrets. Protected
  returns are bound to the exact operation, initiating Client/session/generation and execution host. Changing account,
  host or route invalidates stale validation; another account of the same provider has a distinct identity.'
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-plans-verify.py run-gates
risk_class: owner_drift
reasoning_tier: high
context_scope: appearance_and_shell_control_census
implementation_surfaces:
- Plans/UI_Wiring_Rules.md
node_compile_hint:
  mode: doc_standardized_planunit
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/share/puppet-master/2026-10-14-editor-customizer/PROPOSAL-canon.md, SHA-256 8b8f3179c3970cb165e4fb4722eb02381f0456faad235c4330207d2bec5f5431
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-13-terminal-customizer/PROPOSAL-canon-followups.md, SHA-256 1e0739b70d9b0f8c55f8df4747d80ff099baae6d40caf6ae784dc13864d580b0
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-13-notifications/NOTES.md, SHA-256 f09d2b8856652950762b6580b8ebab43022bdf053272738f52720de25922a895
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-13-wallpapers/OWNER-PROPOSAL.md, SHA-256 07778e16e4bc6082aa1d56435a826692662718069ceaaa2f20e37ae56984ba2d
  (approved campaign source lineage; not native implementation evidence)
- /mnt/Cursor/share/puppet-master/2026-10-13-panel-dnd-resize/NOTES.md, SHA-256 03a80f0dea3235ea637149bbec63626c4a4be8521078f9dd601f2b691f03d2d6
  (approved campaign source lineage; not native implementation evidence)
- Plans/Wiring_Matrix.md#WM-093
- Plans/UI_Command_Catalog.md#UCC-204
- Plans/Commands_System.md#CS-102
- /mnt/Cursor/share/puppet-master/2026-10-16-plans-pass2/sources/2026-10-14-terminal-round3--LANDING.md, SHA-256
  4d6556ff98168f22719c5d401c4e677d5d380d2ef370b67a838cb3aa45301c2d (source lineage; not native certification)
- /mnt/Cursor/share/puppet-master/2026-10-16-plans-pass2/sources/2026-10-15-panels-picker-back--NOTES.md, SHA-256
  29bac44f166cb8e0e67f4f00634cb15d0a3be576eb2f68e7e19606f3a4a1a71c (source lineage; not native certification)
preserved_exact_tokens: []
negative_constraints: []
owner_hints:
- Plans/UI_Wiring_Rules.md
```

ContractRef: ContractName:Plans/Wiring_Matrix.md#WM-093, ContractName:Plans/UI_Command_Catalog.md#UCC-204, ContractName:Plans/Commands_System.md#CS-102


### UIW-044 - Hosted Chat Forward And Reverse Coverage

```yaml
plan_unit_id: UIW-044
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: |-
  The port's control census follows UCC-208 and WM-096 (DL-232). Existing production-intent entries carry the actual hosted producer locations; they are not duplicated per renderer. Required forward coverage checks the domain identity and revision, placement fields, one dispatch, availability and disabled reason, exact-session terminal handoff, file click/double-click/modifiers and user-versus-agent focus. Required reverse coverage checks host tab close and activation updating the corresponding chat card, a stored preference updating both Settings and chat, a chat-sheet change updating its existing Settings row, application/project/current-chat ELI5 separation, and switching chats without carrying another chat's override. History default is checked on an unsaved workspace and a saved unpinned workspace, preserving the saved false; changing that default never changes the current pin. History pin and Keep open remain local no-event actions, resizing commits once, and menus/hover/disclosure/redraw dispatch nothing. The guided-tour teaching surface remains isolated from the hosted chat during the accepted tour. Source-hashed native dispatcher, handler, scope/storage and accessibility proof remain required before certification; HTML controls and browser checks satisfy only concept review. For integrated concept 59ca2d4382 the reconciliation specifically includes run tabs active in any visible panel, captures delivered to the original thread and composer destination after a thread switch, context actions on their own tab's thread, and attachment identity plus bounded More Info. The surfaces lane reports these concept checks; this unit is not a fresh browser or native verification receipt. The older project-only concept adapter is historical evidence; application ELI5 persistence is now required through SSYS-059 and the versioned app route, with native implementation still unproven, and Thought Stream preference/preview checks do not establish a live reasoning renderer. The final hover press regression, carry-over layout sweep and films remain pending the owning lanes. Astra's round-2 negative check leaves capture composer attachment/list/insertion destination handling open: after the origin composer changes, these paths must restore the saved destination or refuse before draft mutation. Isolated direct delivery is fixed; retaining the originating thread alone does not pass the composer-destination case. Shared editor-revealed state must also clear for collapsed or hidden Home bodies and when another page is in front. Astra finds that shared state still stale in this snapshot, even though the separate run-card visibility wrapper passes those cases. PM7 PC1/S5/G1: hosted chat keeps exact command/local identities and Settings ownership while adding the Pip editor and Processes domain. Shared hover/overlay/rig teardown applies; redraw/cheer/preview never creates a second commit or runtime. G1 B (Jared 2026-10-30) restores the view-local ui.activity_detail.pin / chat.activity.pin; a pinned thread switch replaces the data and cancels stale subscriptions, while an unpinned switch closes detail. Amended DL-260, Jared 2026-10-31: only real product behavior remains an implementation requirement.
gui_related: true
gui_classification_reason: Defines forward and reverse verification for visible hosted chat controls.
split_recommended: false
depends_on:
- DL-232
- UCC-208
- UIW-040
- UIW-041
- UIW-042
- UIW-043
unblocks: []
acceptance_criteria:
- The producer census has one command or local disposition per control and a reverse consumer for each changed
  projection.
- Unknown/stale targets, unavailable candidates, refused Settings saves and agent-opened tabs preserve state
  and focus.
validation_surfaces:
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
- python3 scripts/pm-plan-index.py validate
risk_class: hosted_chat_owner_drift
reasoning_tier: high
context_scope: chat56_pmconcept7_port
implementation_surfaces:
- Plans/UI_Wiring_Rules.md
node_compile_hint:
  mode: owner_presentation_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Plans/Decision_Log.md#DL-185
- /mnt/Cursor/share/puppet-master/2026-10-09-home-panels-terminal/DECISIONS.md, SHA-256 0d2b45466c91734e15fd8659e9a8e3b17b70d92be785421e57e084dc8daf6b64
  (D3, D4, D7, D8, D9, D26, D27, D28)
- /mnt/Cursor/share/puppet-master/2026-10-22-chat56-port/CONTRACT.md, SHA-256 10adf449002887257c2a95eb97bf25d923e68a1650264622b6461e954f87389b
  (concept integration lineage, not native API authority)
- /mnt/Cursor/share/puppet-master/2026-10-22-chat56-port/handoff/plans-sources/integrated-behavior-59ca2d4382.md,
  SHA-256 108510ec4a80a24dc8a3fe05d7c45ebb7632934cd5b36bfd4edb3f01f833c649 (lead integration brief, corroborated
  against concept source; not native or final visual verification)
- /mnt/Cursor/share/puppet-master/2026-10-22-chat56-port/handoff/plans-sources/capture-destination-r2-gap.md,
  SHA-256 9f8937823eeac12174ab07a023a4c3d5b867bf94b498e99e5b96aeaafb691208 (Astra round-2 verified composer
  destination gap; corrects the broad integrated capture claim)
- '/mnt/Cursor/share/puppet-master/2026-10-22-chat56-port/handoff/plans-sources/astra-r2-verified-capture-visibility.md,
  SHA-256 00e29db6dca53bbaeb5f3414acd13be6b36ab5c7af2f61a4ccfdf45e9158bcd7 (frozen partial independent review:
  shared editor visibility and composer destination gaps; separate run-card visibility passes)'
preserved_exact_tokens:
- Keep open
negative_constraints:
- Do not turn concept checks into native handler or storage evidence.
compatibility_only_notes: []
stale_retired_dispositions: []
owner_hints:
- Plans/UI_Wiring_Rules.md
```

ContractRef: ContractName:Plans/Wiring_Matrix.md#WM-096, ContractName:Plans/UI_Command_Catalog.md#UCC-208, ContractName:Plans/Settings_System.md#SSYS-055


### UIW-045 - PM7 Work And Pip Surface Wiring

```yaml
plan_unit_id: UIW-045
unit_type: requirement
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: |-
  W1–W9, B1–B6, S5, G1–G10. Every visible control in WM-097 has an exact census row; repeated rows use stable IDs, never array positions. Menu open and local view changes write nothing; work mutations call owner handlers after permissions/currentness and match keyboard/pointer requests. Reduced Motion and disabled states preserve meaningful feedback without activation; ack ≤100 ms and commit once. Full Activity Detail replaces only the small view; G1 B (Jared 2026-10-30) restores ui.activity_detail.pin / chat.activity.pin. Pin keeps detail open across switches while data follows the new thread; unpinned detail closes on a switch, without a runtime or Settings write. Resources subscribes only while visible; stale requests cannot leak samples across Project/server/environment. One overlay/hover/loader/Pip kit and one work projection; no injection hooks, synthetic resize or replacement observers. D11/G4, PM7 Step4, 2026-10-30: System status is a small read-only overlay popover, reached from the existing status-bar System status item and the Processes System services link. ui.system_status.open and ui.system_status.close are typed local visibility actions, with statusbar.system_status, work.open_system_status and system_status.close binding families. Service owner links use the existing ui.settings.route.open action and system_status.service.open_settings binding, selecting code.editing.lsp-server-catalog for language servers, system.mcp.server-list for MCP servers or web.index.enable for the search index. They open Settings and reveal the owner row without writing a value or controlling a service. The popover has close/Escape/outside closure, return focus and the common overlay/Glass plate; unavailable owner navigation says why. WM-097’s optional concept_sources records pair stable control families with the joined source paths and exact tokens. They witness source alignment only; native dispatcher, owner, focus, storage and effect evidence stays partial until implemented. Pin/Processes, work-panel tabs and quit actions keep their stable IDs even when a concept data-action spelling differs. D7/D8/D13, PM7 companion review fix1, 2026-10-30: WM-097’s reverse source-control census and action-specific local payload validation close the visible work-detail controls. Local owner selection never dispatches cmd.agents.open_thread; actual Assistant thread open, browser port open, scheduled Cancel and terminal Rerun use UCC-210’s existing owner routes. Clipboard and owner-surface navigation are declared local actions. Missing control dispositions or invalid local payloads fail focused checks; source anchors still certify no native signal or effect. G2/F3-1, Jared follow-ups 2026-10-30: Activity Detail widens first, then at the column limit docks and squeezes messages if at least 360 px remain, otherwise covers the transcript at full height. Notice stage placement uses the one bell anchor and the theme menu’s resting top on every page with the inbox closed (selector wrapper bottom plus its gap, not title-bar bottom; negative stage drop is allowed); while the inbox is open the lead’s 2026-10-30 exception keeps the stage under that inbox through the shared inbox owner’s measured stage offset. Other controls and the chat head do not trigger clearance. F3-5: body/action/dismiss clicks on entering or leaving cards dispatch nothing on every page, Usage included; pointer routing passes through, with no queued dispatch or late reactivation. Reduced Motion settles placement/removal instantly. F3-6: read the authoritative inbox push after its sprout owner opens it, using resting/destination height, and refresh it on content/height changes or resize; close clears it. Bindings retain their existing owner routes and count; no geometry or entry-state field becomes a persisted preference or runtime mutation. QA round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Q13/CC5: the owner-backed work dock provider gives a live process and the next pending scheduled run a 60000 ms presentation lifetime from first exposure in that thread’s dock projection. Key freshness by thread, work identity and run start/occurrence time; repaint or returning to the same run does not restart it, while a restarted/new occurrence gets a new lifetime. At elapsed >=60000 the non-needs line leaves. Needs-you lines bypass expiry and remain until the owning question/input is answered. One next-expiry timer requests a redraw; it owns no work, schedule or persisted state and expiry never stops/cancels/deletes work. Existing dock priority, at-most-three budget and transcript visibility gates remain; full work remains reachable through Activity and the panel. Q12 amends G4: every Project’s Resources includes This computer and Puppet Master’s own services, which are shared and belong to no individual Project, alongside that Project’s own servers. An empty Project says that nothing in this Project is running, above the shared rows; it does not look empty or report another Project’s work as its own. Shared machines show only environments with running work. Metadata/freshness is available on tab entry; the existing visible-only 2 s sampling owner remains. Permission, exact host/environment identity and stale disclosure remain authoritative; shared read scope creates no Stop/Restart/Stop all or service-control authority. DL-259 FS-1, 2026-10-31, supersedes Q17’s dimming: hover/focus emphasis begins only at an actual control in its affects region, including an embedded plate control; plain text, empty space and the picture alone trigger none. Affected marks take a one-pixel theme accent ring, with the shared soft glow in Glass and ink in NieR; their connecting lines and the job-card edge take accent, and the linked read-back takes the shared wash. Hover/focus never lowers another cast part’s opacity or recolours a Pip body, seat or label; each retains its intrinsic colours. Genuine owner-state quietness remains independent of hover. Scheduled emphasises only a row/mark with a drawn partner and never dims unrelated marks. Keyboard focus uses the same emphasis, Reduced Motion settles it instantly, and emphasis changes no layout or owner state. One shared affects/partner owner serves every sheet; there is no per-sheet hover engine. DL-259, Jared 2026-10-31: Q2 A: Jared confirmed on 2026-10-31 that staged toasts stay below the open bell inbox through the shared inbox owner’s measured stage offset; it is his ruling, not an unresolved lead exception. Closed-inbox theme-menu resting-top placement and entry/exit click guards remain.

  The same census, generation fences and shared projection now cover application Goal/Crew/Assistant Plan/scheduled tasks, incoming requests and app pause. Selectors bind actual scope/Server/thread/run/occurrence; switching Project or focus never retargets a Stop, Cancel, terminal Rerun, incoming decision, capture attachment or retained detail. Resource reads stay visible-only and read-only, and dock presentation expiry never stops work.
gui_related: true
gui_classification_reason: Defines visible PM7 presentation and interactions.
split_recommended: false
depends_on:
- DL-255
- UIW-024
- UIW-025
- UIW-043
unblocks: []
acceptance_criteria:
- Keyboard/pointer controls submit identical scoped typed requests and acknowledge within the stated timing/one-commit
  gate.
- Stale/disabled/unsupported targets retain an accessible exact reason and make no prohibited effect.
- Closing/replacing the view releases overlays, rig/loader subscriptions and resource sampling; no injection/synthetic-resize/private
  owner remains.
- 'QA round 2, Jared 2026-10-30; DL-258; GUI 7d586bad18: Q13/CC5: the owner-backed work dock provider gives a live process and
  the next pending scheduled run a 60000 ms presentation lifetime from first exposure in that thread’s dock projection.
  Key freshness by thread, work identity and run start/occurrence time; repaint or returning to the same run does not
  restart it, while a restarted/new occurrence gets a new lifetime. At elapsed >=60000 the non-needs line leaves. Needs-you
  lines bypass expiry and remain until the owning question/input is answered. One next-expiry timer requests a redraw;
  it owns no work, schedule or persisted state and expiry never stops/cancels/deletes work. Existing dock priority, at-most-three
  budget and transcript visibility gates remain; full work remains reachable through Activity and the panel. Q12 amends
  G4: every Project’s Resources includes This computer and Puppet Master’s own services, which are shared and belong
  to no individual Project, alongside that Project’s own servers. An empty Project says that nothing in this Project
  is running, above the shared rows; it does not look empty or report another Project’s work as its own. Shared machines
  show only environments with running work. Metadata/freshness is available on tab entry; the existing visible-only 2
  s sampling owner remains. Permission, exact host/environment identity and stale disclosure remain authoritative; shared
  read scope creates no Stop/Restart/Stop all or service-control authority. DL-259 FS-1, 2026-10-31, supersedes Q17’s
  dimming: hover/focus emphasis begins only at an actual control in its affects region, including an embedded plate control;
  plain text, empty space and the picture alone trigger none. Affected marks take a one-pixel theme accent ring, with
  the shared soft glow in Glass and ink in NieR; their connecting lines and the job-card edge take accent, and the linked
  read-back takes the shared wash. Hover/focus never lowers another cast part’s opacity or recolours a Pip body, seat
  or label; each retains its intrinsic colours. Genuine owner-state quietness remains independent of hover. Scheduled
  emphasises only a row/mark with a drawn partner and never dims unrelated marks. Keyboard focus uses the same emphasis,
  Reduced Motion settles it instantly, and emphasis changes no layout or owner state. One shared affects/partner owner
  serves every sheet; there is no per-sheet hover engine.'
- 'DL-259, Jared 2026-10-31: Q2 A: Jared confirmed on 2026-10-31 that staged toasts stay below the open bell inbox through
  the shared inbox owner’s measured stage offset; it is his ruling, not an unresolved lead exception. Closed-inbox theme-menu resting-top placement
  and entry/exit click guards remain.'
validation_surfaces:
- "scripts/pm-shard-plans.py"
- "scripts/pm-plan-index.py"
- "scripts/pm7-build-check.py"
- "scripts/pm-plans-verify.py"
risk_class: owner_drift
reasoning_tier: high
context_scope: pm7_build_20261029
implementation_surfaces:
- Plans/UI_Wiring_Rules.md
node_compile_hint:
  mode: owner_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- "DL-260/DL-280 source lineage only (no product DOM or CSS obligation): #themeMenuWrap, MENU_GAP and --pmn-push were concept selector/paint shims. F3-447 owns the theme-menu resting-top anchor; F3-461 supplies the inbox owner’s resting/destination-height stage offset, update triggers and close cleanup."
- reports/pm7-build-20261029/IDS.md
- Concepts/Icon-Concepts/Opus5.5icon/README.md
- /mnt/Cursor/share/puppet-master/2026-10-29-pm7-build-decisions/README.md — Jared's answers (2026-10-30)
- 'PM7 final FS-1: chatpip fc1aa3f503 / deliverable 8ae180658e; pmx-system generatedCss and scheduling linkStyle are
  source evidence, not native APIs.'
- "DL-260 source lineage only (no product API or implementation obligation): PM_WORK was the concept work-projection adapter; dock eligibility and lifetime are DR-078/ACD-476 product presentation rules."
preserved_exact_tokens: []
negative_constraints:
- Do not treat concept JavaScript or static fixtures as native runtime certification.
owner_hints:
- Plans/UI_Wiring_Rules.md
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-255, ContractName:Plans/UI_Wiring_Rules.md#UIW-024, ContractName:Plans/UI_Wiring_Rules.md#UIW-025, ContractName:Plans/UI_Wiring_Rules.md#UIW-043




Q22 appearance amendment (Jared, 2026-10-30; Plans/Decision_Log.md#DL-257): current appearance contracts use five ordered families and ten variants. Earlier override-only or eight-theme evidence is historical, not current acceptance. Settings_System SSYS-043 owns the retired-key migration and retained NieR Adjust rows.

## DL-270 storage, paging and backup surfaces (2026-10-31)

### UIW-046 - Storage Health And Backup Status Are Projections; Paging And The Inspector Read Through Commands

```yaml
plan_unit_id: UIW-046
unit_type: wiring_rule
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: |-
  DL-270. A display of owner state is a projection, not a wiring row: Storage health (each storage group's usage against its disk budget, reclaimable bytes, last compaction; SP-340), the Last verified backup line and the line saying what a restore from it would lose (BRS-031) dispatch nothing and receive no production row, because a row asserts a real cmd.* identity (UIW-018). Their actions are the existing commands: cmd.settings.open_storage_retention opens Storage health, cmd.storage.compaction.request is the only manual space action (Reclaim space), and cmd.backup.verify, cmd.backup.open_details and cmd.backup.open_history are the backup consumers. Reverse coverage is required: a completed reclaim updates the last-compaction line from the storage_maintenance_operation result, and a completed verification updates the Last verified backup line from the latest verification receipt joined with its capture point (time and last event), with an explicit no verified backup state. The record inspector opens a record only through cmd.storage.open_value; every control that does so is its own element row on that command, and filtering, paging, selection and expansion inside the inspector are view-local and ephemeral and dispatch nothing (the viewer rule of FinalGUISpec). Older chat history loads through cmd.chat.load_older only: the Load 50 older button and the history list's near-top threshold are two producers of one request that returns one sealed 50-item page, never a replay of events; the control is required, not optional (ACD-242). Opening a thread and expanding an item add no paging command: open reads the first page, expand reads one body. pm db dump, pm inspect, pm tail and pm export are command-line tools, not UICommands, and take no row. This unit owns only the wiring rule; storage content, budgets and page format stay with SP-338 to SP-340 and BRS-031.

  Application chat history uses the same sealed 50-item paging owner with exact app/Server/thread/cursor, no Project fallback or event replay. Full Server app backup and Project converted-record backup retain their distinct owner scopes; Safe shows last complete backup separately from last verified and any newer failed/unverified attempt. Application inspector/health views remain readers, never writers or proof of current authority.
gui_related: true
gui_classification_reason: Governs how Storage health, backup status, the record inspector entry and chat paging controls bind to commands.
split_recommended: false
depends_on: [UIW-018, UIW-044, WM-098, DL-270, SP-339, SP-340, ACD-242, BRS-031]
unblocks: []
acceptance_criteria:
  - "Storage health and the Last verified backup line have no production row and no command, and each names its reverse source."
  - "The Reclaim space, record-open and Load 50 older controls each resolve one command and one sole handler."
  - "In-inspector filter, paging, selection and follow dispatch nothing, and opening a record writes no file."
  - "A thread opens without replay and loads older pages only through cmd.chat.load_older."
validation_surfaces:
  - "python3 scripts/pm-plans-verify.py validate-wiring-matrix"
  - "python3 scripts/pm-plan-index.py validate"
risk_class: storage_projection_row_or_replay_on_open
reasoning_tier: high
context_scope: dl270_storage_wiring
implementation_surfaces:
  - "Plans/UI_Wiring_Rules.md"
  - "Plans/Wiring_Matrix.production.json"
node_compile_hint:
  mode: static_wiring_rule_only
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - "Plans/Decision_Log.md#DL-270"
preserved_exact_tokens:
  - "cmd.storage.open_value"
  - "cmd.chat.load_older"
  - "Load 50 older"
negative_constraints:
  - "Do not give a projection a production row."
  - "Do not make Load 50 older optional or replay events to open a thread."
owner_hints:
  - "Plans/UI_Wiring_Rules.md"
```

ContractRef: ContractName:Plans/Wiring_Matrix.md#WM-098, ContractName:Plans/Decision_Log.md#DL-270, ContractName:Plans/UI_Command_Catalog.md#UCC-212


### UIW-047 — Footage return fences and route-disable wiring

```yaml
plan_unit_id: UIW-047
unit_type: wiring_rule
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: 'UIW-047. cmd.free_models.route.disable. DL-272: WM-099 and CS-108 own the single new route-disable producer
  and command. Keyboard and pointer carry the same route/provider/policy scope and expected catalog/policy generations.
  Refusal, readonly storage, unknown target, stale result or missing owner leaves accepted configuration unchanged. Its
  result refreshes the same originating row; it never revokes another account, changes model order or cancels in-flight
  work. Existing Sign in/fallback/cancel/retry routes retain protected input custody, initiating Client/control network,
  operation and return-generation fences; no raw code or token enters ordinary persistence. One shared feedback owner
  preserves Ready accounts during additions and supplies current reasons and truthful outcomes.'
gui_related: true
gui_classification_reason: Defines user-visible setup/feedback or its exact owner-routed control.
split_recommended: false
depends_on:
- DL-272
- MS-121
- MA-045
unblocks: []
acceptance_criteria:
- 'DL-272: WM-099 and CS-108 own the single new route-disable producer and command. Keyboard and pointer carry the same
  route/provider/policy scope and expected catalog/policy generations. Refusal, readonly storage, unknown target, stale
  result or missing owner leaves accepted configuration unchanged. Its result refreshes the same originating row; it
  never revokes another account, changes model order or cancels in-flight work. Existing Sign in/fallback/cancel/retry
  routes retain protected input custody, initiating Client/control network, operation and return-generation fences; no
  raw code or token enters ordinary persistence. One shared feedback owner preserves Ready accounts during additions
  and supplies current reasons and truthful outcomes.'
validation_surfaces:
- python3 scripts/pm7-canon-check.py
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-shard-plans.py --check --config Plans/sharding_config.json
risk_class: owner_identity_and_truthful_feedback
reasoning_tier: high
context_scope: pm7_footage_review_20261101
implementation_surfaces:
- Plans/UI_Wiring_Rules.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- Lead BATCH-FOOTAGE-REVIEW.md, 2026-11-01
- Concepts/onboarding/opus-5.5 at7d2dd568be76874ff8b4d3e82bad3701226d248c (source lineage only)
preserved_exact_tokens:
- UIW-047
- cmd.free_models.route.disable
negative_constraints:
- Do not infer native handlers, trust, success, credential authority or governance readiness from a concept or static
  fixture.
owner_hints:
- Plans/UI_Wiring_Rules.md
```

### UIW-048 - Settings Levels Origin Details And Exact Owner Writes

```yaml
plan_unit_id: UIW-048
unit_type: wiring_contract
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: |-
  Settings controls render SSYS-059/063's one effective result for an immutable target context. Changed plus a 1px control outline, origin-word Details, Varies, Where it applies, six-difference summary, searchable Set for, Change view, Recent changes and explicit reset targets are typed local presentation over owner results; local open/close/hover/filter/preview never writes a setting or emits a domain event. The scope-label switch starts Off. Disabled/offline/stale/managed/limited choices expose the owner's reason with keyboard/focus parity and no color-only meaning.

  Exactly five Settings primaries remain: cmd.settings.open, cmd.settings.transaction.preview, cmd.settings.transaction.apply, cmd.settings.transaction.rollback and cmd.settings.export. Navigation preserves setting/manager/detail, level/key, Project-or-app, actual Computer/Device/Client, route/query/scroll/focus and continuation generation/expiry and authorizes no domain work. Apply requires the current exact preview/hash, offered level/key, per-setting/owner revisions, sole writer, permission/mode and idempotency; terminal saved state needs readback/result, not an acknowledgement. Human edits target origin; agents use SSYS-065. All chats/All terminals explicitly targets Everywhere. Batch done/not_reached/refused queues nothing and claims no distributed atomicity.

  Every one of 38 manager descriptors retains its owner-specific target fields, home/reach/whole-version/switch contract and exact copy subtransaction. Reach/installation/auth/readiness are separate; read-only external profiles and protected built-ins stay protected. Owner results drive single outcome/retarget/Undo. Row controls, hosted Customize/Usage/AI controls, managers, History/Compare/Reset, Transfer and New Project receive exact reverse coverage and action-source extraction. Missing handler, writer, mapping or admitted edition remains typed unavailable.
gui_related: true
gui_classification_reason: This unit governs visible controls, context, feedback, accessibility or visual acceptance.
depends_on:
- DR-040
- DR-041
- DR-084
- DR-085
- DR-089
unblocks: []
acceptance_criteria:
- Each primary has one exact request_schema_ref/result_schema_ref pair, sole handler, current state selector, closed
  disabled reason, permission/currentness and effect/return contract.
- Every visible and agent producer has forward and reverse touch coverage, with stable action-source extraction and
  typed local/no-persist distinctions.
- Pointer/keyboard/accessibility, offline/stale/refusal, duplicate dispatch and wrong-scope/exact-return negatives
  are specified together.
- Unregistered names remain command_not_registered and missing native handlers remain handler_unavailable; no optimistic
  saved/sent/completed state.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-settings-layering-check.py
- scripts/pm-plans-verify.py
- scripts/pm-touch-closure-verify.py
risk_class: scope_actor_dispatch_or_return_drift
reasoning_tier: high
context_scope: projects_refresh_pass2_20261103
implementation_surfaces:
- Plans/UI_Wiring_Rules.md
- Plans/Settings_System.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#UIW-048
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#approved-2026-11-03
preserved_exact_tokens:
- Changed
- 1px
- Details
- '38'
- Everywhere
negative_constraints:
- Do not create duplicate primaries, false domain handlers for local controls, focus-based targets, forged human authority,
  unregistered events or native proof from static rows.
owner_hints:
- Plans/Settings_System.md#SSYS-059
- Plans/Settings_System.md#SSYS-063
- Plans/Settings_System.md#SSYS-065
- Plans/UI_Command_Catalog.md#UCC-214
- Plans/Wiring_Matrix.md#WM-100
```

ContractRef: ContractName:Plans/Settings_System.md#SSYS-059, ContractName:Plans/Settings_System.md#SSYS-063, ContractName:Plans/Settings_System.md#SSYS-065, ContractName:Plans/UI_Command_Catalog.md#UCC-214, ContractName:Plans/Wiring_Matrix.md#WM-100


### UIW-049 - No Project Reads Requests Conversion And Exact Return

```yaml
plan_unit_id: UIW-049
unit_type: wiring_contract
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: |-
  An application control binds actual scope_kind=application, project_id=null, Server/Computer/thread-or-draft/roots, actor and operation generation. Where chooses a draft place before first message and is not the composer message destination. No project is a fixed switcher target; existing cmd.project.switch_active_tab and cmd.project.open_in_new_workspace_tab are amended in place. Here/All chats and offline lists state scope, never fabricate a Project or move work by focus. Folder open/delete and attachment save use the actual lazy folder owner; deletion is explicit and unchecked by default.

  Cross-project reads use projects.* tools with source-Computer/current read grants and the DR-088 coverage object; coverage expansion and request preview are local. Existing cmd.thread.request and cmd.thread.spawn plus thread.await keep their registered continuity owners. Send/incoming decisions bind the exact body/target/generation, sender authority and independent receiver Off/Ask me/mode/ceiling, max three automatic round trips and typed delivery/refusal. Sender YOLO cannot answer the receiver's retained approvals. Do not register a second transport or infer new facade primaries from preview labels.

  Both conversion choices bind the same fresh manifest, actual destination, required owner receipts and current permission/root/Stop evidence. Regular human apply and N27's guarded agent route share the same owner; an agent never clicks a person-only approval. New Project listing and copy/check precede cutover; only one live writer/index remains. Report/Resume/Cancel/Undo return to the exact operation and retained thread. N25 successors and schedule fences/explicit re-admission are mandatory; no permission, mutable scope, latest-version, board or profile transfer. Stale/ambiguous/late/canceled/expired returns refuse before mutation and preserve source state.
gui_related: true
gui_classification_reason: This unit governs visible controls, context, feedback, accessibility or visual acceptance.
depends_on:
- DR-087
- DR-088
- DR-091
- UIW-048
unblocks: []
acceptance_criteria:
- Each primary has one exact request_schema_ref/result_schema_ref pair, sole handler, current state selector, closed
  disabled reason, permission/currentness and effect/return contract.
- Every visible and agent producer has forward and reverse touch coverage, with stable action-source extraction and
  typed local/no-persist distinctions.
- Pointer/keyboard/accessibility, offline/stale/refusal, duplicate dispatch and wrong-scope/exact-return negatives
  are specified together.
- Unregistered names remain command_not_registered and missing native handlers remain handler_unavailable; no optimistic
  saved/sent/completed state.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-plans-verify.py
- scripts/pm-touch-closure-verify.py
risk_class: scope_actor_dispatch_or_return_drift
reasoning_tier: high
context_scope: projects_refresh_pass2_20261103
implementation_surfaces:
- Plans/UI_Wiring_Rules.md
- Plans/assistant-chat-design.md
- Plans/Project_Sync_and_Backbone.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#UIW-049
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#approved-2026-11-03
preserved_exact_tokens:
- scope_kind=application
- project_id=null
- Where
- No project
- N25
negative_constraints:
- Do not create duplicate primaries, false domain handlers for local controls, focus-based targets, forged human authority,
  unregistered events or native proof from static rows.
owner_hints:
- Plans/assistant-chat-design.md#ACD-508
- Plans/assistant-chat-design.md#ACD-509
- Plans/assistant-chat-design.md#ACD-510
- Plans/assistant-chat-design.md#ACD-511
- Plans/Project_Sync_and_Backbone.md#PSB-007
- Plans/UI_Command_Catalog.md#UCC-216
- Plans/Wiring_Matrix.md#WM-102
```

ContractRef: ContractName:Plans/assistant-chat-design.md#ACD-508, ContractName:Plans/assistant-chat-design.md#ACD-509, ContractName:Plans/assistant-chat-design.md#ACD-510, ContractName:Plans/assistant-chat-design.md#ACD-511, ContractName:Plans/Project_Sync_and_Backbone.md#PSB-007, ContractName:Plans/UI_Command_Catalog.md#UCC-216, ContractName:Plans/Wiring_Matrix.md#WM-102


### UIW-050 - Reviewed Project Drafts And Actual File Tool Roots

```yaml
plan_unit_id: UIW-050
unit_type: wiring_contract
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: |-
  Projects/New Project consumes PJCT-009/PWIZ-037's one reviewed draft and current-answer applicability. Launcher/ways/sections/Edit/Back/Review/Advanced/Details/filters are typed local controls, never generic Project create/clone/init commands or O55/PJX APIs. Changing source/Computer/way/owner fields invalidates incompatible cached branch/auth/inspection and Review; a valid return cannot revive abandoned work. Actual owner receipts drive Creating/recovery and N15 app AI/Later returns; no separate success timer or duplicate remote create. Existing provider-vocabulary, DL-273 retirement-at-entry/resume/activation and FO-22 rules remain.

  Rename, refresh, archive/remove/open_settings/delete_data, inspect/remote.add, native clone/fetch/sync/publish, source_location repoint versus Project move, Starters, Backup/Recovery Kit and per-forge create/fork use the single centrally registered owner identity and exact request/result edition. Projects/New Project/conversion, Settings and Doctor are reverse consumers of those rows. Navigation is no-persist, refresh reads the registry, Remove is list-only and strong deletion stays Storage-owned. Import from another app is explicitly unavailable, not a fake command. Existing switch/open-new-tab commands stay single.

  Ordinary app file/attachment/search/notebook/memory/editor/terminal/browser controls bind actual Computer/Host/Environment/root/file/version/session rather than CWD, HOME or a default Project. Foreign Project references stay read-only under their source grant; mutation enters the actual target owner. PM worktree/SCM/debug/backup operations retain intrinsic target requirements. Converted future context re-resolves while live processes/profile/history remain original. Viewers never replay effects. Keyboard/pointer, unsaved-buffer safety, exact origin/return and closed unavailable reasons cover both app and original Project variants.
gui_related: true
gui_classification_reason: This unit governs visible controls, context, feedback, accessibility or visual acceptance.
depends_on:
- DR-086
- DR-087
- DR-091
- UIW-049
unblocks: []
acceptance_criteria:
- Each primary has one exact request_schema_ref/result_schema_ref pair, sole handler, current state selector, closed
  disabled reason, permission/currentness and effect/return contract.
- Every visible and agent producer has forward and reverse touch coverage, with stable action-source extraction and
  typed local/no-persist distinctions.
- Pointer/keyboard/accessibility, offline/stale/refusal, duplicate dispatch and wrong-scope/exact-return negatives
  are specified together.
- Unregistered names remain command_not_registered and missing native handlers remain handler_unavailable; no optimistic
  saved/sent/completed state.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-plans-verify.py
- scripts/pm-touch-closure-verify.py
risk_class: scope_actor_dispatch_or_return_drift
reasoning_tier: high
context_scope: projects_refresh_pass2_20261103
implementation_surfaces:
- Plans/UI_Wiring_Rules.md
- Plans/Project_System.md
- Plans/Planning_Wizard.md
- Plans/Source_Control_System.md
- Plans/FileManager.md
- Plans/Tools.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#UIW-050
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#approved-2026-11-03
preserved_exact_tokens:
- FO-22
- DL-273
- N15
- no-persist
negative_constraints:
- Do not create duplicate primaries, false domain handlers for local controls, focus-based targets, forged human authority,
  unregistered events or native proof from static rows.
owner_hints:
- Plans/Project_System.md#PJCT-009
- Plans/Project_System.md#PJCT-012
- Plans/Planning_Wizard.md#PWIZ-037
- Plans/Source_Control_System.md#SCS-025
- Plans/FileManager.md#F-084
- Plans/Tools.md#T-187
- Plans/UI_Command_Catalog.md#UCC-215
- Plans/Wiring_Matrix.md#WM-101
```

ContractRef: ContractName:Plans/Project_System.md#PJCT-009, ContractName:Plans/Project_System.md#PJCT-012, ContractName:Plans/Planning_Wizard.md#PWIZ-037, ContractName:Plans/Source_Control_System.md#SCS-025, ContractName:Plans/FileManager.md#F-084, ContractName:Plans/Tools.md#T-187, ContractName:Plans/UI_Command_Catalog.md#UCC-215, ContractName:Plans/Wiring_Matrix.md#WM-101


### UIW-051 - App Goal Crew And Automation Authority Controls

```yaml
plan_unit_id: UIW-051
unit_type: wiring_contract
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: |-
  Existing Goal commands and open-editor navigation, Crew/configure/start/stop/message/participant controls and Crew Auto keep their sole runtime owners and gain only explicitly selected app editions. Save versus approved objective proposal, frozen participant/roster/parent ceilings, exact body/run/control/claim/Stop state and real app roots remain checked. Goal/Crew Activity, Home/Agents/Processes/History, participant transcripts, board and conversion reports render the same owner projections; one message board/store/cancel path remains. App Crew configuration is a thread-bound saved owner record, not another Settings value. A missing source or app writer graph stays unavailable rather than reconstructing truth from events.

  Permission controls distinguish actual human approval, mode authority and prior build_grant authority. Always scopes are explicit and never preselected, paths never Everywhere, and source-loosening acceptance is separate from trust. Grant preview/approve/revoke are Permissions-owned; approve/expand/renew is human-only, exact Plan/preview/current permission/target/Stop bound. Agents cannot issue their own grant or borrow one through another Project/chat. Ordinary YOLO push/publish does not show a fake human confirmation. Y1 lease/created-work-branch and PS-147 verified created-resource cleanup limits remain.

  What the build did is a shared work/History receipt view with exact target/authority/outcome, including stale/pending/unknown/refused; no extra action log or build.* event is inferred. Stop uses the existing run owner and fences children. Undo dispatches only an eligible exact owner inverse; compensation is labeled, and No safe Undo is explicit. Grant/currentness/refusal, scope and list/details controls get complete local/command/agent forward and reverse closure, exact accessibility and original-source return.
gui_related: true
gui_classification_reason: This unit governs visible controls, context, feedback, accessibility or visual acceptance.
depends_on:
- DR-090
- DR-091
- UIW-049
unblocks: []
acceptance_criteria:
- Each primary has one exact request_schema_ref/result_schema_ref pair, sole handler, current state selector, closed
  disabled reason, permission/currentness and effect/return contract.
- Every visible and agent producer has forward and reverse touch coverage, with stable action-source extraction and
  typed local/no-persist distinctions.
- Pointer/keyboard/accessibility, offline/stale/refusal, duplicate dispatch and wrong-scope/exact-return negatives
  are specified together.
- Unregistered names remain command_not_registered and missing native handlers remain handler_unavailable; no optimistic
  saved/sent/completed state.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-plans-verify.py
- scripts/pm-touch-closure-verify.py
risk_class: scope_actor_dispatch_or_return_drift
reasoning_tier: high
context_scope: projects_refresh_pass2_20261103
implementation_surfaces:
- Plans/UI_Wiring_Rules.md
- Plans/Goal_Runtime_System.md
- Plans/Collaborative_Workflows.md
- Plans/Permissions_System.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#UIW-051
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#approved-2026-11-03
preserved_exact_tokens:
- build_grant
- YOLO
- What the build did
- No safe Undo
negative_constraints:
- Do not create duplicate primaries, false domain handlers for local controls, focus-based targets, forged human authority,
  unregistered events or native proof from static rows.
owner_hints:
- Plans/Goal_Runtime_System.md#GRS-086
- Plans/Goal_Runtime_System.md#GRS-087
- Plans/Collaborative_Workflows.md#CWR-045
- Plans/Permissions_System.md#PS-147
- Plans/Permissions_System.md#PS-148
- Plans/UI_Command_Catalog.md#UCC-217
- Plans/UI_Command_Catalog.md#UCC-218
- Plans/Wiring_Matrix.md#WM-103
- Plans/Wiring_Matrix.md#WM-104
```

ContractRef: ContractName:Plans/Goal_Runtime_System.md#GRS-086, ContractName:Plans/Goal_Runtime_System.md#GRS-087, ContractName:Plans/Collaborative_Workflows.md#CWR-045, ContractName:Plans/Permissions_System.md#PS-147, ContractName:Plans/Permissions_System.md#PS-148, ContractName:Plans/UI_Command_Catalog.md#UCC-217, ContractName:Plans/UI_Command_Catalog.md#UCC-218, ContractName:Plans/Wiring_Matrix.md#WM-103, ContractName:Plans/Wiring_Matrix.md#WM-104


### UIW-052 - App Plan Modes Schedule Manager And Independent Pause

```yaml
plan_unit_id: UIW-052
unit_type: wiring_contract
status: accepted
owner_doc: Plans/UI_Wiring_Rules.md
canonical_text: |-
  Plan/Deep Plan, all six strategies and the existing Plan card/version/revise/export/Build/Build With Crew/Build As Goal/Build At controls work in explicit app scope through APR-073/074 and the existing command owners. Freeze exact Plan identity/version/hash/steps, real roots/Computer/runtime/tools/permission, adherence and To-Do bindings; planning does not synthesize a Project repo/worktree. Historical versions are read-only. A revision invalidates the old exact schedule and shows Schedule needs update; no latest-version substitution occurs. Send to Planning Wizard still requires an explicit real Project and fresh person-started handoff.

  Schedule Message create/update/cancel/Send now, execution windows, Build At, recurring task/Goal/Crew/Plan targets and quota consent share SQR-019's Server timers, source/cancel custody and occurrence idempotency. Build At writes one schedule/window transaction, never a parallel execution_window.create. Saved sheet text/attachments/destination and frozen mode/model/account/team/target stay exact. App pause uses cmd.runtime.automation_pause.set's explicit Server/app variant with its own operational epoch; Project pause remains unchanged. Only a user clears either latch, and missing pause custody is unavailable rather than off. Client closure, tab/Project switches and dock expiry never dispatch, move timers, clear Stop or authorize a send.

  Cards, wand, four-tab Schedule Manager, Plan/To-Dos, Home/Processes/attention/History and conversion report bind exact app/Project/Server/thread/target/occurrence and return. Twice-checked permissions/roots/account/tools/writer/task+scope Stop, DST/grace/missed rules and final-dispatch currentness remain. Conversion fences old pending authority and explicitly re-admits the mapped frozen target with fresh consent and both stop contexts, retaining source history. Local views emit no domain event; accepted app schema/payload variants require complete source graph and do not revive goal.scheduled or app Wizard/PRD/Orchestrator.
gui_related: true
gui_classification_reason: This unit governs visible controls, context, feedback, accessibility or visual acceptance.
depends_on:
- DR-091
- DR-092
- UIW-051
unblocks: []
acceptance_criteria:
- Each primary has one exact request_schema_ref/result_schema_ref pair, sole handler, current state selector, closed
  disabled reason, permission/currentness and effect/return contract.
- Every visible and agent producer has forward and reverse touch coverage, with stable action-source extraction and
  typed local/no-persist distinctions.
- Pointer/keyboard/accessibility, offline/stale/refusal, duplicate dispatch and wrong-scope/exact-return negatives
  are specified together.
- Unregistered names remain command_not_registered and missing native handlers remain handler_unavailable; no optimistic
  saved/sent/completed state.
validation_surfaces:
- scripts/pm-projects-refresh-contracts.py
- scripts/pm-plans-verify.py
- scripts/pm-touch-closure-verify.py
risk_class: scope_actor_dispatch_or_return_drift
reasoning_tier: high
context_scope: projects_refresh_pass2_20261103
implementation_surfaces:
- Plans/UI_Wiring_Rules.md
- Plans/Assistant_Plan_Runtime.md
- Plans/Scheduling_and_Quota_Resume.md
- Plans/Contracts_V0.md
- Plans/UI_Command_Catalog.md
- Plans/Wiring_Matrix.md
node_compile_hint:
  mode: planning_contract
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- /mnt/Cursor/PuppetMaster-Evidence/tests/projects-refresh-20261030/pass2/PLANS-EDIT-PLAN.md#UIW-052
- /mnt/Cursor/share/puppet-master/2026-11-02-projects-pass2/README.md#approved-2026-11-03
preserved_exact_tokens:
- Plan/Deep Plan
- Build At
- Schedule needs update
- cmd.runtime.automation_pause.set
- goal.scheduled
negative_constraints:
- Do not create duplicate primaries, false domain handlers for local controls, focus-based targets, forged human authority,
  unregistered events or native proof from static rows.
owner_hints:
- Plans/Assistant_Plan_Runtime.md#APR-073
- Plans/Assistant_Plan_Runtime.md#APR-074
- Plans/Scheduling_and_Quota_Resume.md#SQR-019
- Plans/Scheduling_and_Quota_Resume.md#SQR-020
- Plans/Contracts_V0.md#CV-368
- Plans/UI_Command_Catalog.md#UCC-219
- Plans/Wiring_Matrix.md#WM-105
```

ContractRef: ContractName:Plans/Assistant_Plan_Runtime.md#APR-073, ContractName:Plans/Assistant_Plan_Runtime.md#APR-074, ContractName:Plans/Scheduling_and_Quota_Resume.md#SQR-019, ContractName:Plans/Scheduling_and_Quota_Resume.md#SQR-020, ContractName:Plans/Contracts_V0.md#CV-368, ContractName:Plans/UI_Command_Catalog.md#UCC-219, ContractName:Plans/Wiring_Matrix.md#WM-105
