# Shard 017: Build practices for user projects

Source: `Plans/Plan_To_Node_Compilation.md`

Source lines: L2610-L2722

Source SHA256: `83a02ade14903db2339b7535d072bb4d79070cc091281029ab75cd0d6c0a00f3`

---

## Build practices for user projects

### PNC-040 - Build practices and evidence on each compiled request

```yaml
plan_unit_id: PNC-040
unit_type: requirement
status: accepted
owner_doc: Plans/Plan_To_Node_Compilation.md
canonical_text: >-
  For DL-2615 plans, size each PNC-013 request so its own items can be checked with its prerequisites.
  Split again if needed. At WorkGraph construction freeze a binding inventory independent of the proposed
  requests. Preserve the approved snapshot, source and acceptance IDs, objective, surfaces, read and write
  sets, features, dependencies, validators, criteria and their item, rule or deferral lineage through repair
  and restart. PNC-038 binds rule fixtures as generated tests and existing oracles as reused tests, with
  commands and artifacts even for rule-only requests. PNC-039 defers only the named work. Keep live criteria,
  validators and proof obligations even on blocked requests. Resolve every blocker against the frozen scope.

  Bind feature_folder and walls or the decision declining layout. The unit_stage_card gives a builder working
  from this packet alone its feature-map entry and driver, effective comment rule and published API paths only
  in that mode, document rule and named documents, frozen silencing switches and heavier tests. Retain
  ordinary write conflicts for shared places. Registering separate feature folders edits no shared list.

  Give each approved item one stable check entry in test_binding.check_entries keyed by item identity. Bind
  Action through its real surface, inputs, changes or stays, Result, Second look, any Still works line, the
  reason for failure or broken control, oracle, cases, commands, tests and artifacts. A missing Still works
  line is an Auditor note. Retain every additional observation separately even for equal outputs. Allocate
  harness and evidence requirements to the observations that need them. Unallocated requirements apply
  throughout the unit. Imported checks need the same evidence. Never derive expectations from observed
  outcomes or accept internal checks alone. Where a fact decides the result, vary it alone with the other
  facts fixed, keep the working neighbour and joint cases, and distinguish duplicate setup facts.

  The six ordering lists and both scope sets have distinct unpadded entries. A hard or blocks_start dependency
  and required_before_start require completion before start. ordering_only, blocks_completion and
  required_before_completion require completion before completion. soft, parallel_ok and dependency_refs
  alone supply no order. Check unblocks and required_after_start against the first relation and
  required_after_completion against the second. A transitive start claim needs a final start edge and
  executable completion order up to that edge. Refuse cycles, backward phases and impossible driver order.

  Preserve or create one PWIZ-114 journey per split feature. Use PNC-038 designation and graph repair to
  place it on one member whose completion follows every sibling. Fail closed if no target qualifies. The
  journey gates only feature review and completion. No individual unit waits for this replay. A merged
  journey counts as an ordinary check of its unit. Repeat the inventory comparison at construction, final
  audit and EP-101 intake. Name missing, duplicate, extra and changed bindings. At intake check structure
  without execution evidence. Consume the accepted ExecutorIntakeReport before activation. Require the
  actual BuildStarted event for execution.

  Follow EP-3102 and PWIZ-124. Independently accept each check and recipe before the build it covers.
  Link and reaccept each program, harness or helper revision before use. Exclude its writer and all affected
  builders as approvers. Keep approval IDs unique across complete histories. Recompute accepted_check_sha256
  from binding and actual execution_inputs as a JSON object with those keys. Use compact sorted-key UTF-8 JSON,
  Unicode unescaped and arrays in order. Resolve each prior_receipt_refs entry and final run against the
  Executor's independent digest of the whole receipt in that encoding. For changes prove the intended failure
  on the unchanged baseline. For stays prove success there and failure on a distinct deliberately broken
  copy. Repeat for each revision. Check actual intervals as well as coordinator order. Only driver-proof items
  on a recorded first build can substitute no_prior_build_ref and passing first-build runs. Verify every
  driver item against the independent coordinator event before accepting dependent checks, including journeys.
  No unreachable item establishes a driver.

  For each applicable screen attempt join the independently accepted recipe to issued capture evidence
  for the exact run, target build and throwaway profile. A fresh non-builder follows the unchanged steps and
  films every permitted view in one capture at requested and effective 60 fps. Enforce PWIZ-124's protected
  boundary. Check the project or application recording family, calibrated continuous segments, health,
  retained bytes, every frame exactly once on sheets, Action and both coded assertions against the expected
  outcome. H-012 retains the film, sheets and assertions together. A screenshot or a submitted digest alone
  earns no credit. Keep non-screen observations independent.

  Before counting final proof check actual starts, outputs and completions against executable order.
  For a split replay require every completed sibling output and receipt on the owner's exact final build.
  Under PWIZ-125 and PG-062 a fresh Verifier who built none of the feature replays it in the current final
  review round before reviewers read. Repeat after any build change or review restart.

  Preserve ATS-026 receipts and ATS-027 statuses at unit, feature and summary, including retained failures
  after a later pass. Only a proven current passed run earns credit. A historical result alone stays display-only.
  Bind PWIZ-117 unreachable items to their not-run records and blockers. Resolve each current ATS-005 approval
  against its exact scope and redaction record. After the remaining work is done, report
  completed_with_approved_verification_exception separately under ATS-404. Preserve blocked status. Reject
  ambiguous assignments and identity collisions. Refusing an attributable malformed or stale replay leaves
  independent unit dispositions intact and supplies no feature or summary credit.
gui_related: false
gui_classification_reason: Defines compiler and evidence contracts without a new interface.
depends_on: [DL-2615, PNC-011, PNC-013, PNC-016, PNC-038, PNC-039, PWIZ-113, PWIZ-114, PWIZ-117, PWIZ-118, PWIZ-119, PWIZ-120, PWIZ-121, PWIZ-124, PWIZ-125, ATS-005, ATS-026, ATS-027, ATS-401, ATS-404, EP-101, EP-3102, PG-062]
unblocks: []
acceptance_criteria:
  - "Reconcile every scoped request, stage card, check and observation with the independent inventory before activation."
  - "Reject unsupported start or completion claims, missing rule tests, dropped live criteria and unapproved exceptions."
  - "Require accepted revisions, prior controls, driver proof and all applicable retained evidence for each final check."
  - "Require current joined replay only for a split feature and preserve ordinary unit completion separately."
  - "Keep every retained status and exact proof credit distinct across all three projections."
validation_surfaces:
  - python3 scripts/pm-prd-planning-runtime-validate.py
  - python3 scripts/test_pm_build_practice_contracts.py
  - python3 scripts/pm-plan-index.py validate
risk_class: test_gap_escape
reasoning_tier: high
context_scope: planning_build_practices
implementation_surfaces: [Plans/Plan_To_Node_Compilation.md, Plans/plans_to_code_handoff.schema.json, Plans/prd_planning_runtime_contracts.json, Plans/build_practice_handoff_fixtures.json, scripts/pm-prd-planning-runtime-validate.py, scripts/pm_build_practice_contracts.py]
node_compile_hint: {mode: accepted_planning_only, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - Plans/Decision_Log.md#DL-2615
  - Plans/Planning_Wizard.md#PWIZ-124
  - Plans/Planning_Wizard.md#PWIZ-125
preserved_exact_tokens:
  - "check entry"
  - "feature_folder"
  - "test_binding"
negative_constraints:
  - No projected result or exception substitutes for passing evidence.
  - No WorkNodes, NodeSeeds, executable queues or build tasks are created by this unit.
owner_hints: [Plans/Plan_To_Node_Compilation.md, Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-013, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-038, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-039, ContractName:Plans/Planning_Wizard.md#PWIZ-124, ContractName:Plans/Planning_Wizard.md#PWIZ-125, ContractName:Plans/Automated_Testing_System.md#ATS-404, ContractName:Plans/Executor_Protocol.md#EP-3102, ContractName:Plans/Progression_Gates.md#PG-062
