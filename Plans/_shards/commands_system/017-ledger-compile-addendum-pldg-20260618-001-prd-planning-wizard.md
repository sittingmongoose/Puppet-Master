# Shard 017: Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard

Source: `Plans/Commands_System.md`

Source lines: L3654-L3714

Source SHA256: `bab7669e1b935673810cd7198246209c4e19f9f76617ecb0afdd1b4e6f673654`

---

## Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260618-001-prd-planning-wizard` into this existing owner or consumer doc. It does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### CS-052 - Planning Command State And Recovery Semantics

```yaml
plan_unit_id: CS-052
unit_type: requirement
status: accepted
owner_doc: Plans/Commands_System.md
canonical_text: 'Commands_System may expose user-authored command presets, slash-command shortcuts, or palette entries that invoke Planning Wizard and Plan Compile UICommands, but UI_Command_Catalog owns the typed command payloads, results, permission and enablement guards, disabled reason codes, receipt effects, idempotency, stale-projection behavior, and recovery routes. For topic navigation, reopen, defer, annotation revision, approve PRD, Approve And Build, pause, cancel, resume, retry, inspect blocker, inspect evidence, inspect assignment, request bounded recompile, and open resulting build, Commands_System records only invocation/display boundaries and must reference the UI command contract rather than restating or weakening it.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves the command invocation/display surface without treating Commands_System as the UICommand semantic owner.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "A user-authored preset that invokes pause, cancel or resume points at the UI_Command_Catalog contract for the command's payload, result and guards instead of restating them."
- "A preset that would invoke Plan Compile while the projection is stale does not bypass the catalog's stale-projection guard."
- "For Approve And Build, pause, cancel, resume or retry, the Commands_System surface records the invocation and display boundary only, with receipt effects and idempotency left to the catalog contract."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: owner_drift
reasoning_tier: standard
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Commands_System.md
- Plans/UI_Command_Catalog.md
- Plans/Planning_Wizard.md
- Plans/Orchestrator_Page.md
- Plans/prd_planning_runtime_contracts.json
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0154
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/08-gui-threads-and-navigation.md#SRC-GUI
source_atom_ids:
- atom-0154
decision_refs: []
correction_refs: []
preserved_exact_tokens:
- Approve And Build
- pause
- cancel
- resume
- inspect evidence
negative_constraints:
- Do not define UICommand payload/result schemas in Commands_System.
- Do not allow user-authored command presets to bypass UI_Command_Catalog enablement or stale-projection guards.
owner_hints:
- Plans/UI_Command_Catalog.md
- Plans/Commands_System.md
- Plans/Planning_Wizard.md
- Plans/Orchestrator_Page.md
```
