# Shard 056: Build practices addendum (DL-2615, 2026-12-02)

Source: `Plans/Executor_Protocol.md`

Source lines: L13351-L13565

Source SHA256: `fff1b3c6a5d738bdea9b228ec14e90d5ab128c5b1224b4a94649bd72877e5bdc`

---

## Build practices addendum (DL-2615, 2026-12-02)

DL-2615 makes the build practices defaults for what Puppet Master builds in a user's project. This addendum defines the Executor's per-unit verification loop, feature layout and file rules, and stronger guards for repeated mistakes. It creates no WorkNodes, NodeSeeds or build tasks.

### EP-3102 - The loop for each unit through the real surface

```yaml
plan_unit_id: EP-3102
unit_type: requirement
status: accepted
owner_doc: Plans/Executor_Protocol.md
canonical_text: >-
  For each WorkNode compiled from a plan with the build-practice records, the Executor runs PWIZ-124's loop on its
  runnable acceptance-item checks that Plans/Plan_To_Node_Compilation.md binds. Run PNC-038's bound rule fixtures
  under their existing contract. For a feature whose
  journey crosses more than one compiled WorkNode, the journey's completion proof is PG-062's independent replay on
  the joined build. When compilation merges the journey into one WorkNode, it stays an accepted check of that
  WorkNode, counts for its completion and needs no separate replay. EP-101 owns test binding intake, with EP-104
  and EP-106 for the existing handoff. Use PNC-013's request binding and the source-control baseline from EP-100.

  For an item the compile binding in Plans/Plan_To_Node_Compilation.md records as not run because its required
  surface is unreachable, retain that result and follow
  PWIZ-117's capability blocker or exact approved verification exception. Before this loop uses the compiler's
  check-entry companion, that contract must carry the planned not-run disposition and reason under the same
  acceptance-item identity. For each runnable item, take the check accepted under
  Plans/Plan_To_Node_Compilation.md#PNC-043 before building the change. A done condition of the request runs in this
  loop like such a check, without a second look. A builder never edits, replaces or weakens an accepted check alone;
  such a change goes back through that acceptance. The Executor runs the check for the builder from outside its
  workspace and returns the item, what was done, what was expected and what was seen
  (Plans/Plan_To_Node_Compilation.md#PNC-044). For behaviour that changes, run it on the unpatched build and show it
  failing for the reason the requirement names, subject to the first-driver case below. For a surface that needs a first driver unit under PWIZ-117, accept that unit's own
  checks before building it and prove the driver inside it. When there is no prior build, record its absence and
  run the accepted driver-proof checks for the first time on the first build under ATS-402. For those driver-proof
  items only, the recorded absence and that proof replace the prior-build runs and receipts. Every other check
  that uses the driver, including a journey, is accepted after that proof:
  Plans/Plan_To_Node_Compilation.md#PNC-043 puts the acceptor's yes before any unit is built and the check's first run
  after the proof. Show the driver reaching the intended
  target before counting a dependent check's failure as missing behaviour. For behaviour that must stay the same,
  show the check passing on the unpatched build and failing on a copy broken on purpose.

  After building, run the same check and verify both the telling result and the second look that only the promised
  behaviour can satisfy. A second look can use a fresh session, close and reopen, or an independent read through
  another surface. Follow ATS-003: drive a UI through real controls. For a back end, cause the saved state through
  its real surface, including a public API write or an event the service records by itself, and read it back
  through the public API. Where the product offers no way to read that state, show it through an outcome its users
  can observe that only the saved state explains. Do either after a restart when persistence across restart is
  promised. Check a result it does not
  save through that API. Observe a CLI's exit status, output and file effects and exercise a library through its
  consumer contracts. Internal checks can add proof. A code-only check or a stand-in cannot prove user-visible work.

  Run ATS-403's bug-fix route inside this loop. Keep the before and after proof with the tested builds under
  ATS-404. For every runnable acceptance-item check, join each ATS-026 TestRunReceipt to the compiled check
  identity through its test-case reference and to the exact tested build through target and evidence references.
  Keep the driver-reachability evidence where required, the failing unchanged-build receipt for changed behaviour,
  both the passing unchanged-build and failing deliberately broken-control receipts for unchanged behaviour, and the
  final-build receipt showing the result and second look. Only the final-build evidence can satisfy completion.
gui_related: false
gui_classification_reason: The loop defines runtime verification on existing surfaces and adds no visual presentation.
depends_on: ["DL-2615", "EP-100", "EP-101", "PWIZ-117", "PWIZ-124", "ATS-003"]
unblocks: []
acceptance_criteria:
  - "Save a note or setting through real controls, close the app, start a fresh session and reopen the saved value. The unchanged build fails for the missing behaviour and the fixed build passes both reads. Evidence from trials with a wrong saved row, a cache-only value and a success message without a saved record each fails."
  - "Run on a new surface with an unreachable driver target, then with the real target running but the behaviour absent. The evidence distinguishes the target failure from the requirement failure and only the latter counts as the expected red run."
  - "In a product with both a CLI and a UI, create data through the CLI and check status, output and file effects. Read back the same data through the UI and show the cross-surface result in the run evidence."
  - "Check that cancelling keeps existing saved data. Record a pass on the unchanged build, a fail on a deliberately broken copy and a pass after the change, confirmed by a fresh read of the prior value."
  - "Run a bug fix and inspect its evidence. The same failing input shows the original symptom before the fix and passes the new regression check after it."
  - "An item runs with the one check its check_acceptance_receipt names. A run with a second check that the Executor wrote for the same item completes nothing."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: unverified_execution_completion
reasoning_tier: high
context_scope: executor_test_binding
implementation_surfaces: ["Plans/Executor_Protocol.md"]
node_compile_hint: {mode: executor_test_binding_intake, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md#DL-2615"
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A5"
  - "pm-mail 1202203048 (pm7-build, 2026-12-02): owner split"
  - "First reading of the plan stack, 2026-12-23, point M5 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/panel-1/RULINGS-worknode.md)"
preserved_exact_tokens:
  - "WorkNode"
  - "unpatched build"
  - "real surface"
  - "second look"
  - "consumer contracts"
  - "stand-in"
negative_constraints:
  - "Do not count a launch or reachability failure as proof of missing behaviour."
  - "Do not accept a code-only check or a stand-in as proof of user-visible work."
  - "Do not substitute a different check after building the change."
owner_hints: ["Plans/Executor_Protocol.md", "Plans/Automated_Testing_System.md", "Plans/Plan_To_Node_Compilation.md", "Plans/Planning_Wizard.md"]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Executor_Protocol.md#EP-100, ContractName:Plans/Executor_Protocol.md#EP-101, ContractName:Plans/Executor_Protocol.md#EP-104, ContractName:Plans/Executor_Protocol.md#EP-106, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-013, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-038, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Planning_Wizard.md#PWIZ-117, ContractName:Plans/Planning_Wizard.md#PWIZ-124, ContractName:Plans/Automated_Testing_System.md#ATS-003, ContractName:Plans/Automated_Testing_System.md#ATS-402, ContractName:Plans/Automated_Testing_System.md#ATS-403, ContractName:Plans/Automated_Testing_System.md#ATS-404, ContractName:Plans/Automated_Testing_System.md#ATS-026, ContractName:Plans/Progression_Gates.md#PG-062, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-043, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-044

### EP-3103 - Feature folders, walls and file rules during the build

```yaml
plan_unit_id: EP-3103
unit_type: requirement
status: accepted
owner_doc: Plans/Executor_Protocol.md
canonical_text: >-
  The Executor applies the feature layout that Plans/Plan_To_Node_Compilation.md binds wherever the plan applies
  PWIZ-118. It keeps each feature
  in one folder and registers it through the product's framework. Use reserved file names for discovery only when
  that framework supplies no registration route, so adding a feature needs no central list in that case. There, a
  missing piece or a name used twice fails the build with a message. Keep the
  walls around the parts that must stay fast. Give each piece of saved or shared state one writer. Put types and contracts
  both sides need in a shared place that imports neither side and that both sides may import. Forbid imports straight
  across a wall, including re-exports and types, and imports into the shared place from either side. Run the plan's heavy work away from the part that draws. Mark hot paths in their file names, run the
  plan's check that bans the slow things the language lets it catch there, and keep strict compiler and type
  settings on. Run PG-062's comment check under the project's effective rule. For existing
  projects this layout applies to new and touched features. Move old code only in its own task with a failing
  example that shows why. Where the plan declines the layout, add no walls or layout machinery.
  Each unit works in the place it names under PWIZ-118: its feature folder where the layout applies, otherwise the
  directories or files it changes or creates. A unit that changes no project file, such as one that proves an
  existing driver under PWIZ-117, names the part of the project it verifies. Add no folder for the layout's sake
  where the layout does not apply. A unit that needs something across a wall goes through the shared place or asks
  at run time, never by an import; the plan records that decision and its reason.

  Apply the effective comment rule recorded under PWIZ-121 from SSYS-078. Put what a comment would say into a name,
  a type, a test or a check. Add a silencing switch during the build only when no other way exists, naming the
  line, the check it silences and why, for the PWIZ-124 session's approval under PWIZ-119; on a refusal remove the
  line and fix the code. Leave comments that predate the work alone unless the work order asks for cleanup. In a
  requested cleanup, keep an old comment about behaviour forced from outside only if its outside link can be added
  and the constraint and link written as one sentence. List each rule a removed comment carried and keep it open
  until it becomes a name, a type, a test or a check. The cleanup is done only when a listing of the whole scope
  the user asked to clean shows nothing more to remove and no code file in that scope is left unchecked or skipped.

  Apply PWIZ-121's document rule. Add only the documents the unit names: feature-map entries and driver files
  under PWIZ-117, and documents the user asks for as part of the product, which are created.
  Leave the plan documents in Puppet Master's storage under POA-002. A user-requested plan export is an explicit
  deliverable and goes where the user asks.
gui_related: false
gui_classification_reason: This unit defines how the Executor applies a plan's layout and file policy to a build.
depends_on: ["DL-2615", "PWIZ-118", "PWIZ-119", "PWIZ-121", "PG-062", "SSYS-078", "POA-002"]
unblocks: []
acceptance_criteria:
  - "Build a second feature in an app with framework registration, then in a fixture whose framework has no route for it. Verify the feature folders are discoverable through their respective routes and the fallback edits no central list."
  - "Run PG-062 against the built app and a simple CLI whose plan declines the layout. In the app, the evidence shows only legal shared imports, heavy work away from drawing, one state writer and old saved data loading. Inspect the file names and compiler/type configuration for the planned hot paths and strict checks. The CLI adds no wall machinery."
  - "Apply the layout in an existing project and inspect the diff. The new and touched features follow it, and an older untouched feature moves only if the work is separately planned with the failing example."
  - "Run a normal build and verify its diff and PG-062 evidence show no comments outside the effective rule, no changes to unrelated existing comments and no unasked documents. Ask for a README or a plan export and verify it is created and allowed while the stored plan remains available."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: unsafe_execution_context
reasoning_tier: standard
context_scope: executor_preflight_context
implementation_surfaces: ["Plans/Executor_Protocol.md"]
node_compile_hint: {mode: source_control_and_model_preflight, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md#DL-2615"
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A items A4 and A11"
  - "pm-mail 1202203048 (pm7-build, 2026-12-02): owner split"
preserved_exact_tokens:
  - "reserved file names"
  - "central list"
  - "shared place"
  - "re-exports"
  - "hot paths"
  - "effective comment rule"
  - "plan export"
negative_constraints:
  - "Do not invent layout machinery where PWIZ-118 says the layout does not apply."
  - "Do not move untouched existing features as part of unrelated work."
  - "Do not put Puppet Master's plan documents into the user's product tree as ordinary build files."
owner_hints: ["Plans/Executor_Protocol.md", "Plans/Progression_Gates.md", "Plans/Settings_System.md", "Plans/Project_Output_Artifacts.md"]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Planning_Wizard.md#PWIZ-117, ContractName:Plans/Planning_Wizard.md#PWIZ-118, ContractName:Plans/Planning_Wizard.md#PWIZ-119, ContractName:Plans/Planning_Wizard.md#PWIZ-121, ContractName:Plans/Planning_Wizard.md#PWIZ-124, ContractName:Plans/Progression_Gates.md#PG-062, ContractName:Plans/Settings_System.md#SSYS-078, ContractName:Plans/Project_Output_Artifacts.md#POA-002

### EP-3104 - A repeated mistake climbs to a stronger guard

```yaml
plan_unit_id: EP-3104
unit_type: requirement
status: accepted
owner_doc: Plans/Executor_Protocol.md
canonical_text: >-
  When EP-102's repeated failure signature shows the same mistake across attempts, the Executor chooses the
  strongest guard that can hold it. First remove the wrong path. If that cannot hold it, use a type, then a build or
  gate check, then a test, in that order. A prose rule under ARC-038 comes last. Use the Attempt Journal (ARC-019)
  to carry forward the real earlier mistake. Record the guard failing on that mistake and passing on a legal
  neighbour. Delete the prose rule line the guard replaces. After the milestone, fold duplicate patterns the work
  created back onto one path. Continue to use EP-102 for repair and escalation decisions.
gui_related: false
gui_classification_reason: This unit defines repair and guard verification behavior.
depends_on: ["DL-2615", "EP-102", "ARC-019", "PWIZ-127"]
unblocks: []
acceptance_criteria:
  - "Feed a repeated failure signature and its earlier failing example into the next attempt. Verify the chosen guard is the first one that can hold the mistake in the stated order and the evidence fails on the earlier bad change and passes on a legal neighbour."
  - "Replace an instruction line with a working stronger guard. Inspect the diff for the removed line and the milestone cleanup for duplicate patterns folded onto one path."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: infinite_repair_loop
reasoning_tier: standard
context_scope: executor_repair_loop_breakers
implementation_surfaces: ["Plans/Executor_Protocol.md"]
node_compile_hint: {mode: executor_loop_breaker_policy, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md#DL-2615"
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A10"
  - "pm-mail 1202203048 (pm7-build, 2026-12-02): owner split"
preserved_exact_tokens:
  - "repeated failure signature"
  - "Attempt Journal"
  - "legal neighbour"
  - "prose rule"
negative_constraints:
  - "Do not add a prose rule while a stronger guard can hold the fix."
  - "Do not claim a guard works without exercising both the earlier mistake and its legal neighbour."
owner_hints: ["Plans/Executor_Protocol.md", "Plans/agent-rules-context.md"]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Executor_Protocol.md#EP-102, ContractName:Plans/agent-rules-context.md#ARC-019, ContractName:Plans/agent-rules-context.md#ARC-038, ContractName:Plans/Planning_Wizard.md#PWIZ-127
