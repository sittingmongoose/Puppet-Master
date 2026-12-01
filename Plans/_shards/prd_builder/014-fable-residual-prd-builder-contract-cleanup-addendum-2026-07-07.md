# Shard 014: FABLE Residual PRD Builder Contract Cleanup Addendum - 2026-07-07

Source: `Plans/PRD_Builder.md`

Source lines: L1431-L1549

Source SHA256: `7185bbcbafdf717b88923aa737113405f27abf20e35aee9841361f5f4cae6886`

---

## FABLE Residual PRD Builder Contract Cleanup Addendum - 2026-07-07

This addendum closes only residual FABLE Critical/High PRD Builder rows for conflict records, scoring defaults, resource defaults, and approval command naming. It does not certify runtime readiness or create build tasks.

### PRDB-011 - Conflict, Scoring, Resource Defaults, And Approval Command Contract

Amended 2026-11-07 (DL-333): the user resolution command is now `cmd.prd_builder.conflict.resolve`, with the runtime contract row's fields `conflict_id`, `selected_claim_refs` and `resolution_reason` (`Plans/prd_planning_runtime_contracts.json` `ui_command_contracts`; PRDB-024), and `cmd.prd_builder.resolve_conflict` is its compatibility alias.

```yaml
plan_unit_id: PRDB-011
unit_type: schema_contract
status: accepted
owner_doc: Plans/PRD_Builder.md
canonical_text: >-
  PRD Builder conflict resolution uses a typed ConflictRecord and deterministic scoring defaults before a PRD can
  be approved into Planning Wizard. Conflicts record conflict_id, prd_id, field_path, competing_values[], source_refs[],
  confidence_scores[], detected_at_ms, resolution_state, selected_claim_refs[], selected_value?, resolver_actor?,
  resolved_at_ms?, and audit_receipt_ref?. Readiness scoring uses weighted completeness, evidence, conflict, dependency,
  and resource axes, while resource defaults provide explicit time, token, cost, provider, and review placeholders
  instead of silent nulls.
  ConflictRecord field types: conflict_id id; prd_id id; field_path string; competing_values[] list of at least two
  CompetingValue objects, one per competing claim, each with claim_ref (ref, unique within the list: the PRD ledger
  record that makes the claim, which is a candidate requirement atom the controller reduced (PLS-014), an accepted PRD
  Builder decision, a recorded assumption, a user answer or an accepted user correction, the inputs PRDB-007 resolves
  conflicts with and the tie-break criterion below names), withdrawn (boolean, true once the claim's record is
  superseded or invalidated; a withdrawn claim stays listed, is never selected and takes no part in the tie-break),
  overridden (boolean, true for a claim that joined while a resolved_by_user resolution stood; it stays listed and is
  never selected while that resolution stands, and becomes false, joining the tie-break, when the tie-break next runs) and
  value (JSON value: the value the
  claim gives the field at field_path, of the type the PRD declares for that field when it declares one); source_refs[]
  list of ref, every source of every competing claim; confidence_scores[] list of number or null with the same length
  and order as competing_values[], entry i being the confidence the extraction result of claim i recorded, a number
  from 0 to 1 inclusive where higher means more confident (the scale of the collaboration vote confidence in
  Plans/collaboration_event_payloads.schema.json, which CV-315's corroboration confidence is to share), or null
  for a claim no extraction produced (a user answer, a user correction or a decision); detected_at_ms integer
  (milliseconds since the Unix epoch); resolution_state enum resolved_by_user, resolved_by_source_authority,
  resolved_by_user_correction, resolved_by_confidence or blocked_requires_user_decision; selected_claim_refs[] list of
  ref, each a claim_ref of competing_values[]; selected_value? nullable JSON value, the value every selected claim
  carries; resolver_actor? nullable ref, the resolve command's actor_ref for resolved_by_user and the PRD Builder
  controller's actor ref for the other resolved states; resolved_at_ms? nullable integer (milliseconds since the Unix
  epoch), when the current resolution was set, or null in blocked_requires_user_decision; audit_receipt_ref? nullable
  ref, the receipt of the resolution that set the current state: the resolve command's conflict_resolution_receipt for resolved_by_user, and for the other resolved
  states the reduction_receipt, or the conflict_resolution_receipt of the reopen, whose run set it. selected_claim_refs[] is empty, and resolver_actor?, resolved_at_ms? and audit_receipt_ref? are
  null, exactly when resolution_state is blocked_requires_user_decision; selected_value? is null in that state and
  otherwise holds the selected claims' common value, which may itself be JSON null.
  ConflictRecord resolution states and triggers. When the controller's reduction records the conflict (the
  reduction_receipt conflict_refs), and again whenever competing_values[] changes (except under a standing user
  resolution, below) or the conflict is reopened through
  the resolve command's reopen_conflict route (Plans/prd_planning_runtime_contracts.json ui_command_contracts), the
  tie-break steps after explicit user resolution run in order over the
  claims: higher-authority source_ref, then latest accepted user correction, then higher confidence (compared only when
  every remaining claim has a score). Each step keeps the claims it ranks highest, and a step that ranks no claim above
  another keeps them all; the first step after which every kept claim carries one value selects the kept claims and
  sets resolved_by_source_authority, resolved_by_user_correction or resolved_by_confidence, and when no step does, the
  state is blocked_requires_user_decision. An accepted cmd.prd_builder.conflict.resolve sets resolved_by_user from any
  state with its selected_claim_refs; an empty selection or a selection whose claims carry different values is
  refused with invalid_args and writes nothing, and a selected ref that is not an unwithdrawn claim of the record is refused with invalid_args, while a record with no
  unwithdrawn claim is the command's missing_claims disabled state (code blocked_state_required). A resolved_by_user resolution stands while every claim it selected is still unwithdrawn in
  competing_values[]: a claim that joins while that resolution stands is recorded as overridden, leaving the selection
  and resolution state unchanged. The turn records the join as updated (PLS-019). Only a reopen or the withdrawal of a
  selected claim reruns the tie-break while that resolution stands. Claims are never removed from competing_values[];
  when fewer than two claims remain unwithdrawn, the record keeps its current state if it is resolved_by_user and the
  remaining claim is selected, and otherwise the tie-break runs over the one remaining claim, which its first step
  selects, and when none remains the state is blocked_requires_user_decision until a new claim joins, such as the user's answer
  through cmd.prd_builder.answer.upsert; the resolve command's claims_present guard means at least one unwithdrawn claim. No state is terminal: a reopen, or a
  change to competing_values[] outside a standing user resolution, replaces the current resolution, which stays in its
  receipt.
  The resolve command's idempotency key fields are conflict_id and resolution_hash (Plans/prd_planning_runtime_contracts.json
  ui_command_contracts).
  The ConflictRecord resolution_state blocked_requires_user_decision is a blocking conflict for approval.
  PLS-012 uses the same token in its planning-governance closure_status vocabulary. An Approved PRD Pack freezes the
  records it holds, an edit making a new draft.
gui_related: true
gui_classification_reason: PRD conflict review, scoring, and approval are user-visible Planning Wizard handoff surfaces.
depends_on: [PRDB-005, PRDB-007, PRDB-008, PLS-015]
unblocks: []
acceptance_criteria:
  - ConflictRecord tie-break order is explicit user resolution, higher-authority source_ref, latest accepted user correction, higher confidence, then blocked_requires_user_decision.
  - User resolution command is cmd.prd_builder.resolve_conflict with prd_id, conflict_id, selected_value, optional rationale, and actor_ref.
  - "Amended 2026-11-07 (DL-333): the user resolution command is cmd.prd_builder.conflict.resolve with the runtime contract row's fields conflict_id, selected_claim_refs and resolution_reason (Plans/prd_planning_runtime_contracts.json ui_command_contracts; PRDB-024); cmd.prd_builder.resolve_conflict is its compatibility alias; actor_ref travels in the UICommand envelope."
  - Readiness score defaults are completeness 0.35, evidence 0.25, conflicts 0.20, dependencies 0.10, resources 0.10, with approve threshold >= 0.85 and conflicts axis requiring no blocking conflicts.
  - Resource defaults include estimated_tokens = unknown, estimated_cost_microusd = unknown, max_review_minutes = 30, provider_preference = unset, and required_human_review = true when estimates are unknown.
  - The canonical approval command is cmd.prd_builder.approve_for_planning_wizard; compatibility alias cmd.prd_builder.approve_for_planning must project to the canonical command and emit the same approval receipt.
  - confidence_scores[] has the length and order of competing_values[], each entry null or a number from 0 to 1 inclusive; resolution_state takes only resolved_by_user, resolved_by_source_authority, resolved_by_user_correction, resolved_by_confidence and blocked_requires_user_decision, set only by the tie-break on detection, on a change to competing_values[] or on a reopen, and by an accepted cmd.prd_builder.conflict.resolve, a resolved_by_user resolution standing across a new claim while all its selected claims remain unwithdrawn; selected_claim_refs[] is empty and resolver_actor?, resolved_at_ms? and audit_receipt_ref? are null exactly when the state is blocked_requires_user_decision, and selected_value? is null in that state and otherwise the selected claims' common value (possibly JSON null); an empty resolve selection, or one whose claims carry different values, is refused with invalid_args and writes nothing.
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
  - python3 scripts/pm-plans-verify.py lint-contractrefs
  - python3 scripts/pm-audit-closure.py validate --audit-dir Plans/.audits/fable-20260706 --require-closure-matrix --require-effective-status --source-artifact residual_feature_contract_findings.jsonl
risk_class: fable_residual_prd_builder_contract_drift
reasoning_tier: high
context_scope: residual_feature_contract_cleanup
implementation_surfaces:
  - Plans/PRD_Builder.md
  - Plans/Planning_Wizard.md
  - Plans/Planning_Ledger_System.md
node_compile_hint:
  mode: prd_builder_residual_contract_defaults
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
  - fablereport.md:1203
  - fablereport.md:1204
  - Plans/.audits/fable-20260706/buildability_repair_registry.jsonl
source_atom_ids: []
preserved_exact_tokens:
  - "ConflictRecord"
  - "cmd.prd_builder.approve_for_planning_wizard"
  - "cmd.prd_builder.approve_for_planning"
  - "readiness scoring"
  - "resource defaults"
negative_constraints:
  - Do not approve a PRD with unresolved blocking conflicts by scoring alone.
  - Do not silently substitute resource defaults as runtime capacity proof.
  - Do not create WorkNodes, NodeSeeds, executable queues, final node manifests, implementation files, runtime certification evidence, or production build tasks.
owner_hints:
  - Plans/PRD_Builder.md
  - Plans/Planning_Wizard.md
  - Plans/UI_Command_Catalog.md
```
