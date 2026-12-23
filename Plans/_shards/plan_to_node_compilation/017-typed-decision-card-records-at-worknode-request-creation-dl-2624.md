# Shard 017: Typed decision card records at WorkNode request creation (DL-2624, 2026-12-19)

Source: `Plans/Plan_To_Node_Compilation.md`

Source lines: L2985-L3049

Source SHA256: `4ef237b2015479dec6e33d589ff885b33341bdedce840ab1c4461ba0b2c1bf07`

---

## Typed decision card records at WorkNode request creation (DL-2624, 2026-12-19)

### PNC-041 - Typed Decision Card Records In The ApprovedPlanPack

Jared chose on 2026-12-07 (card CARDS-1, answer A) that the planning decisions brought to him are typed decision cards
(Plans/Planning_Wizard.md#PWIZ-133, Plans/Decision_Log.md#DL-2624). This unit says how PlanCompile reads their records.

```yaml
plan_unit_id: PNC-041
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  PlanCompile reads each typed decision card record in the ApprovedPlanPack (Plans/Planning_Wizard.md#PWIZ-133) by
  its recorded state and never applies a card itself. A record whose disposition is approved, denied or
  denied_with_changes, three of the four dispositions of Plans/storage-plan.md#SP-258 (pending, approved, denied,
  denied_with_changes), reached the approved plan text through the Planning Wizard amendment path (PWIZ-027) before
  Approve And Build: PlanCompile compiles that text, and any later change makes a successor ApprovedPlanPack
  (PNC-015). A record still pending, which PWIZ-133 allows at approval only for a soft card, is never applied as a
  change. A card that was not asked has no disposition and is
  a context record: PlanCompile gives it, with its question, its options and its suggested answer, as context to each
  WorkNodeRequest whose source_plan_unit_ids include a unit the card cites, and never as a change, an acceptance
  criterion, a test, a recorded gap or a blocker. It is never re-asked or dispatched, it supplies no default and
  creates no answer, and neither PWIZ-012's zero-incomplete gate nor compile certification counts it as unresolved. A
  gap in the plan is never a context record, whether or not a card points at it: it keeps its PWIZ-012 gap class.
  Genuinely missing owner intent is a required clarification under Plans/Decision_Policy.md#DP-032 that blocks
  Approve And Build and Start Run (PWIZ-133), so it never reaches PlanCompile unresolved, and any other gap the
  approved plan carries reaches the compile as a PNC-038 recorded-gap record that keeps its PWIZ-012 gap class and is
  resolved under that class. Carrying context records needs a companion change in
  Plans/plans_to_code_handoff.schema.json, made with the one PNC-038 requires and before any compile uses this unit:
  a worknode_request field that lists, for each context record, its decision id, its card version and the units it
  cites.
gui_related: false
gui_classification_reason: Defines how compile artifacts read decision records; no visual presentation.
split_recommended: false
depends_on: [PWIZ-133, PWIZ-010, PWIZ-012, PWIZ-027, PNC-013, PNC-015, PNC-038, SP-258, DP-032]
unblocks: []
acceptance_criteria:
  - "PlanCompile compiles the approved plan text and never applies a typed decision card record itself; a record with disposition approved, denied or denied_with_changes reached that text through PWIZ-027 before approval, and a pending record is never applied as a change."
  - "A card that was not asked reaches each WorkNodeRequest whose source_plan_unit_ids include a unit it cites as a context record with its question, options and suggested answer, and never as a change, an acceptance criterion, a test, a recorded gap or a blocker; it is never re-asked or dispatched, supplies no default and creates no answer."
  - "Neither PWIZ-012's zero-incomplete gate nor compile certification counts a context record as unresolved."
  - "A gap in the plan keeps its PWIZ-012 gap class whether or not a card points at it: genuinely missing owner intent never reaches PlanCompile unresolved, and any other gap reaches it as a PNC-038 recorded-gap record resolved under its class."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: unanswered_card_applied_as_change
reasoning_tier: high
context_scope: worknode_request_construction
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/plans_to_code_handoff.schema.json]
node_compile_hint: {mode: semantic_owner_spec, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2624
  - "worknode-lead, pm-mail 1219210700-d00d: not_asked cards travel in the ApprovedPlanPack and are context on each WorkNode their plan_unit_ids touch, never applied, re-asked or dispatched; Plan_To_Node_Compilation had no rule for these rows"
  - "codex-worknode-synthesis, D796, pm-mail 1219210810-1de9"
preserved_exact_tokens:
  - "context record"
  - "never applies a card itself"
negative_constraints:
  - Do not apply a typed decision card record as a change; only the approved plan text compiles.
  - Do not carry a not-asked card as a change, an acceptance criterion, a test, a recorded gap or a blocker, and do not count it as unresolved.
  - Do not turn a gap into a context record or a context record into a gap.
  - Do not create WorkNodes, NodeSeeds or build tasks from this unit.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2624, ContractName:Plans/Planning_Wizard.md#PWIZ-133, ContractName:Plans/Planning_Wizard.md#PWIZ-010, ContractName:Plans/Planning_Wizard.md#PWIZ-012, ContractName:Plans/Planning_Wizard.md#PWIZ-027, ContractName:Plans/storage-plan.md#SP-258, ContractName:Plans/Decision_Policy.md#DP-032, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-013, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-015, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-038
