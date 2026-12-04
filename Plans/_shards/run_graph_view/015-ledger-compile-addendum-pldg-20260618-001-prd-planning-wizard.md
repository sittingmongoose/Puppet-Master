# Shard 015: Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard

Source: `Plans/Run_Graph_View.md`

Source lines: L1051-L1107

Source SHA256: `bac2441e528b34c9d3edf8e5741a9ef5379e7512df4980e0de61e13e47f4b71a`

---

## Ledger Compile Addendum - pldg-20260618-001-prd-planning-wizard

This addendum compiles source-lineage obligations from bootstrap ledger `pldg-20260618-001-prd-planning-wizard` into this existing owner or consumer doc. It does not create WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks.

### RGV-014 - Plan Compile Draft Graph Projection

```yaml
plan_unit_id: RGV-014
unit_type: requirement
status: accepted
owner_doc: Plans/Run_Graph_View.md
canonical_text: 'Orchestrator Plan Compile tab shows immutable source pack, current stage, stage timeline, subagent assignments, PlanUnit coverage, NodeSeed candidates, WorkGraph status, WorkNodeRequest count, testing/model/source-control readiness, audit/repair cycles, blockers, receipts, and handoff status.'
gui_related: true
gui_classification_reason: Includes user-visible GUI/workspace/command/projection behavior.
depends_on: []
unblocks: []
acceptance_criteria:
- The live owner doc preserves every source atom listed in source_atom_ids without treating the ledger as canonical product prose.
- Exact tokens, negative constraints, owner hints, and accepted corrections remain available to future audits through this PlanUnit.
- No WorkNodes, NodeSeeds, executable queues, GoalRuns, implementation files, generated governance artifacts, or production build tasks are created by this compile.
- "For a compile with a source pack and stage records, the Plan Compile tab shows the immutable source pack, the current stage and its timeline."
- "For a compile with assigned subagents and candidate drafts, the tab shows the assignments, PlanUnit coverage and NodeSeed candidates."
- "Given a draft WorkGraph and WorkNode requests, the tab shows the graph’s status and the WorkNodeRequest count."
- "For a compile with an audit or repair cycle, the tab presents the cycle, its available receipts and blockers, testing/model/source-control readiness, and the current handoff status."
- "After handoff, detailed code-generation and WorkNode execution progress appears in the execution views. The Plan Compile tab can still show summarized handoff readiness or final handoff status."
validation_surfaces:
- python3 scripts/pm-plan-index.py validate
- python3 scripts/pm-bootstrap-ledger-validate.py Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard
risk_class: owner_drift
reasoning_tier: standard
context_scope: ledger_to_plans_compile
implementation_surfaces:
- Plans/Run_Graph_View.md
- Plans/Orchestrator_Page.md
- Plans/FinalGUISpec.md
node_compile_hint:
  mode: canonical_planunit_from_bootstrap_ledger
  create_worknodes: false
  create_nodeseeds: false
source_lineage:
- pldg-20260618-001-prd-planning-wizard:atom-0152
- Plans/ledgers/v2/pldg-20260618-001-prd-planning-wizard/source_shards/08-gui-threads-and-navigation.md#SRC-GUI
source_atom_ids:
- atom-0152
decision_refs: []
correction_refs: []
preserved_exact_tokens:
- Plan Compile tab
- stage timeline
- subagent assignments
- WorkNodeRequest count
negative_constraints: []
owner_hints:
- Plans/Orchestrator_Page.md
- Plans/FinalGUISpec.md
- Plans/Run_Graph_View.md
```
