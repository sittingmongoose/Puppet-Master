# Shard 016: Build practices addendum (DL-2615, 2026-12-02)

Source: `Plans/Plan_To_Node_Compilation.md`

Source lines: L2595-L2690

Source SHA256: `d1ef08c118c268306ee5b123ee46f22b19f0f4c5ed61322625f9a5d2fc9e3096`

---

## Build practices addendum (DL-2615, 2026-12-02)

Plans/Decision_Log.md#DL-2615 records Jared's 2026-12-02 request that the build practices be Puppet Master defaults for the software it builds for users. Plans/Planning_Wizard.md#PWIZ-113 to #PWIZ-128 say what the plan records. This unit says what each compiled unit of work carries from it. It creates no WorkNodes, NodeSeeds, executable queues or build tasks.

### PNC-040 - Each Compiled Unit Binds Its Feature Folder, Its Real Surface, Its Check Identity And The Plan-Wide Rules

```yaml
plan_unit_id: PNC-040
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  When PlanCompile drafts WorkNodeRequest records (PNC-013) from a plan that carries the Planning Wizard's
  build-practice records (Plans/Planning_Wizard.md#PWIZ-113 to #PWIZ-128), each request binds the following.

  Its feature folder, from the plan's layout (PWIZ-118), or the plan's record that the layout does not apply.

  Each request is small and independently verifiable: every acceptance item it proves passes or fails on that
  request's own build, except a journey bound as stated below, and the split_merge_sizing stage (PNC-011) splits a
  request whose items cannot.

  For each acceptance item it proves (PWIZ-113), one check entry in its test_binding with: a stable check id derived
  from the acceptance item's id, so that two items with different ids keep separate proof even when their observed
  values match; the item's loop kind, behaviour that changes or behaviour that must stay the same (PWIZ-124); the
  real surface the check uses, which is the surface the item's Action names; the inputs; the
  expected result, taken from the item's approved Result and Second look and never from an observed outcome; the
  completion command that runs the check; and the artifact the check must leave. The entries sit beside the existing
  test_binding fields (generated_test_ids, reused_test_ids, completion_commands, browser_session_required,
  emulator_required, visual_evidence_required and expected_artifacts), and the tests PNC-038 binds for the same
  contracts keep their own entries.

  A request is not ready while an acceptance item it proves has no bound check on the surface its Action names. A
  check through another surface, a unit-level check alone or a static fixture alone never counts for an item a user
  can see, and compile certification fails closed with a finding naming the item. The one exception is an item the
  plan records as not run because its surface is unreachable (PWIZ-117): it is bound with that record, and completes
  only as Plans/Automated_Testing_System.md#ATS-004 and #ATS-005 allow, never as passed.

  Its stage card (PNC-011) carries only the feature-map entry and driver command the unit needs (PWIZ-117), together
  with the plan-wide rules that bind the unit, so that a builder shown only its packet still has them: the project's
  effective comment rule and document rule (PWIZ-121), the silencing switches the frozen plan names for the unit's
  places (PWIZ-119), its feature folder and the walls it must respect (PWIZ-118), and the heavier testing PWIZ-120
  records for its requirements.

  A feature's journey (PWIZ-114) binds as follows. When the feature compiles into one request, the journey is an
  ordinary check entry of that request. When it compiles into more than one request, the journey binds the way PNC-038
  binds a rule whose enforcement is split across several nodes: to one designated request among the feature's
  requests, whose completion WorkGraph construction orders after every other request of the feature, and it counts
  only when it ran against that request's final build together with the completed outputs of every other request of
  the feature, all named in its TestRunReceipt (Plans/Automated_Testing_System.md#ATS-401). It is part of no other
  request's completion. When no request can be designated without making the graph cyclic or breaking its phase
  order, the journey goes through the WorkGraph construction stage's repair route (PNC-016), and if repair gives it no
  target, compile certification fails closed with a finding naming the journey.

  Requests in different feature folders need no write-conflict serialization (PNC-016) for registering their
  features, because adding a feature edits no shared list. A request that writes a shared place, such as the shared
  types or a registry the product's framework requires, keeps its ordinary write-conflict edge.

  This unit needs a companion change made before any compile uses it: in Plans/plans_to_code_handoff.schema.json, a
  worknode_request feature_folder field and a test_binding check entry with check_id, acceptance_item_ref, loop_kind,
  surface, inputs, expected_result, completion_command and required_artifact; and in Plans/prd_planning_runtime_contracts.json,
  the worknode_request_construction stage card refusing a request with an unbound acceptance item and writing the
  plan-wide rules into each stage card. No compile uses this unit until that change lands.
gui_related: false
gui_classification_reason: Compiler contract only; no GUI surface changes.
depends_on: [DL-2615, PNC-011, PNC-013, PNC-016, PNC-038, PWIZ-113, PWIZ-114, PWIZ-117, PWIZ-118, PWIZ-119, PWIZ-120, PWIZ-121, PWIZ-124]
unblocks: []
acceptance_criteria:
  - "Every WorkNodeRequest drafted from a plan with build-practice records names its feature folder or the record that the layout does not apply."
  - "Every acceptance item a request proves has a check entry with a check id derived from the item's id, the surface its Action names, inputs, an expected result from the approved text, a completion command and a required artifact; two items with different ids never share one entry."
  - "Compile certification fails closed, naming the item, when an acceptance item has no bound check on its Action's surface; a check on another surface, a unit-level check alone or a static fixture alone does not count, and an item recorded as unreachable is bound with that record and never completes as passed."
  - "Each stage card carries the unit's map entry and driver command and the plan-wide rules that bind it: the effective comment and document rules, the named silencing switches for its places, its feature folder and walls, and its heavier testing."
  - "A journey of a feature compiled into more than one request binds to one designated request ordered after every other request of the feature and counts only on a run against the joined final builds; it is in no other request's completion."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/plans_to_code_handoff.schema.json, Plans/prd_planning_runtime_contracts.json]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A3; SHA-256 5cd49dc691a2ee7cde2a295c737b70d2f8ece124e1941b7c2613af25f39adb01"
  - "/mnt/Cursor/share/puppet-master/2026-11-30-long-plan-check/REPORT.md, section 7 (a builder shown one part lost every plan-wide rule outside it)"
preserved_exact_tokens:
  - "check entry"
  - "feature_folder"
  - "test_binding"
negative_constraints:
  - Do not certify a request whose user-visible acceptance item has no bound check on the surface its Action names.
  - Do not take a check's expected result from an observed outcome.
  - Do not leave the plan-wide rules out of a unit's stage card.
  - Do not create WorkNodes, NodeSeeds or build tasks from this unit.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-011, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-013, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-016, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-038, ContractName:Plans/Planning_Wizard.md#PWIZ-113, ContractName:Plans/Planning_Wizard.md#PWIZ-121
