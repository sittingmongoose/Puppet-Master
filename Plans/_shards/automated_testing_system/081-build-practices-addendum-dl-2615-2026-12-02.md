# Shard 081: Build practices addendum (DL-2615, 2026-12-02)

Source: `Plans/Automated_Testing_System.md`

Source lines: L16661-L17161

Source SHA256: `c3ab2461defc42d8b1bba9901fa0e3380f4dce944ddbb820516fd3e7f91f2eea`

---

## Build practices addendum (DL-2615, 2026-12-02)

DL-2615 makes the build practices Puppet Master's defaults for the software it builds for users. This
addendum owns the driver and feature map, testing by risk and claim, and honest results and defaults for
user-project builds. These PlanUnits create no WorkNodes, NodeSeeds or build tasks.

- Stage 1. Driver and feature map (ATS-402).
- Stage 2. Independent replay (PG-062).
- Stage 3. Diff audit (PG-062).
- Stage 4. Auditor findings (MS-200) and the evidence check (PG-062).
- Stage 5. Testing by risk and claim (ATS-403 and TCME-009).
- Stage 6. Before-and-after bug proof (ATS-403 and EP-3102).

### ATS-402 - Driver and feature map at project start

```yaml
plan_unit_id: ATS-402
unit_type: requirement
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: >-
  Before Test Strategy v2 (ATS-003) promises a check through a screen, device or service surface, Test
  Capability Discovery and the Test Harness Probe (ATS-002) must prove that surface. Use the project's own
  tooling first, research official options when needed (ATS-006), and install a tool only with ATS-007
  authorization. Start a known build on a throwaway profile with separate data and, where the project uses a
  port, its own port. Refuse a wrong build, instance, account or profile before performing an action. Use the passed
  route only with a current ATS-010 probe receipt and the current record of PWIZ-117's one-time driver proof.
  A missing build or driver, or an existing driver without that proof, takes PWIZ-117's first driver unit. That unit
  builds or proves the driver before dependent checks are accepted. Its proof includes a real action and read-back,
  a fresh session using one map entry, a wrong-target refusal and evidence retained after cleanup. Where the project
  supports concurrent copies, run two isolated copies with separate profiles, data and ports where used. Tear down
  one and show the other finishes its action. A view the product keeps outside automation on purpose, such as a
  protected sign-in window under ATS-004, is not a missing capability: the driver never drives it, and its checks
  prove the permitted handoff into it and the return from it.

  Keep the feature map and thin driver command that PWIZ-117 names beside the project's checks. The map has
  one entry per user flow with its entry point, steps, telling result, read-back and known traps. Add or correct entries
  only for flows the work touches. The driver exposes drive, capture and state. A fresh agent can run a flow
  from its map entry alone. Keep that run's evidence after cleanup of the throwaway profile. PWIZ-121 allows
  these plan-named files.

  If the surface is unreachable, record the attempted target and why in the ATS-010 receipts. Use the
  TestHarnessProbeReport blocked status with its test gap for a missing capability. Report each dependent
  check as not run, with the reason. Use the ATS-027 skipped status for a dependent check left out of the
  run. A required check waiting on the capability uses blocked and the blocker payload. Its WorkNode stays
  blocked under ATS-004, subject to the exact user-approved verification exception in ATS-005. A passing CLI
  smoke check supplies no device or screen evidence.

  On the web, Puppet Master's native path is Browser Program over BrowserRuntimeService (ATS-004). A user's
  external browser suite runs as an ordinary Project process and supplies generic artifacts.
gui_related: false
gui_classification_reason: Defines harness probing and project test files for any surface. It adds no Puppet Master interface.
depends_on: [ATS-002, ATS-007, ATS-010, PWIZ-117]
unblocks: [ATS-404]
acceptance_criteria:
  - "Probe a wrong profile and a wrong target in separate runs. Each receipt identifies the mismatch and shows that the action was withheld."
  - "Probe without a simulator, without a display and with an unconfigured back end. Each receipt names its missing capability and every dependent check shows not run."
  - "Decline a missing tool's installation. The probe records that reason, the dependent checks show not run, and the required WorkNode stays blocked with the blocker payload."
  - "Run a passing CLI smoke check with device UI unavailable. Its receipt shows a CLI pass while the device check stays not run and supplies no device pass."
  - "Give a fresh agent only one feature-map entry. Its run uses the driver to perform and read back the flow on the isolated build, and its evidence remains available after profile cleanup."
  - "Start another build than the plan names. The action is withheld and the receipt names both builds. With the named build, the same action happens once."
  - "Take away one capability while checks on another surface are planned. Those checks run and report their own result, and only the checks that need the missing one show not run."
  - "Where the project supports concurrent copies, start two isolated copies and tear down one. The other finishes its action, and no profile, data folder or port was shared."
validation_surfaces:
  - "python3 scripts/pm-plan-index.py validate"
risk_class: false_test_capability
reasoning_tier: high
context_scope: automated_test_discovery
implementation_surfaces: [Plans/Automated_Testing_System.md, Plans/Planning_Wizard.md]
node_compile_hint: {mode: test_capability_discovery_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md#DL-2615"
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A1, earlier edition SHA-256 96261ae74bc0350dd8fe0c9fab1640df34ce9ac0c8139164371597cba8b7f1df, evening edition SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "pm-mail 1202203048 (pm7-build, 2026-12-02): owner split"
preserved_exact_tokens:
  - "Test Strategy v2"
  - "Test Harness Probe"
  - "throwaway profile"
  - "drive"
  - "capture"
  - "state"
  - "TestHarnessProbeReport"
  - "not run"
  - "blocked"
  - "skipped"
  - "Browser Program"
  - "BrowserRuntimeService"
negative_constraints:
  - "Do not launch on the user's real profile or use the user's real data."
  - "Do not credit a CLI smoke check as device or screen verification."
  - "Do not count a probe or a dependent check that did not run as passed."
owner_hints: [Plans/Automated_Testing_System.md, Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Automated_Testing_System.md#ATS-002, ContractName:Plans/Automated_Testing_System.md#ATS-003, ContractName:Plans/Automated_Testing_System.md#ATS-004, ContractName:Plans/Automated_Testing_System.md#ATS-005, ContractName:Plans/Automated_Testing_System.md#ATS-006, ContractName:Plans/Automated_Testing_System.md#ATS-007, ContractName:Plans/Automated_Testing_System.md#ATS-010, ContractName:Plans/Automated_Testing_System.md#ATS-027, ContractName:Plans/Automated_Testing_System.md#ATS-404, ContractName:Plans/Planning_Wizard.md#PWIZ-117, ContractName:Plans/Planning_Wizard.md#PWIZ-121

### ATS-403 - Extra testing by risk and claim

```yaml
plan_unit_id: ATS-403
unit_type: requirement
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: >-
  Apply the routes recorded under PWIZ-120 through Test Strategy v2 (ATS-003). Use ATS-405's cheapest proof
  that matches the item's risk when the risk sort and the claim call for no extra testing.

  When work adds or changes a parser, or changes in any way the data the product saves or exchanges, run
  property-based and fuzz checks with generated inputs. Such a change includes a new or changed format, changed
  saved values as in a migration, a change to how values are translated on the way in or out, and a change to
  which records an existing surface returns or accepts.

  For a restyle or move that promises it looks the same, require an exact picture match on a frozen
  viewport, theme, data, scale and fonts. Check the real consumers of the changed styles. Use TCME-009 for
  native visual and motion proof.

  For a speed claim, name the workload and measure. Measure the unchanged build's own variation first. Run
  the two builds in alternating runs on the same workload and count completed work on each. Accept a comparison
  only when both builds completed equal work, and report a run that completed less as such, never as faster.
  Report a difference inside that variation as inconclusive and report the measures that stayed flat.

  For a promise about order, concurrency or retries that the plan names as costly to get wrong, the kind of
  promise decides the check. A promise about one known order, such as a retry after a lost answer, needs a
  deterministic replay of that order. A promise about every order, or that something always gets finished, needs
  a bounded model check: a model of the states and steps, checked by a tool such as TLA+, with its bounds, its
  fairness and its assumptions written down. One replayed order never passes such a promise. Each counterexample
  the model finds is replayed on the real code and stays there as a test. Pair the model or the replay with a
  real counterexample test on the code. A project without such a promise plans neither.

  Where a replay is planned, time, chance, the order of work and faults of the network and the disk come in
  through places the test controls. That holds from the first version of that code on, and in an existing project
  from the unit that plans the replay. A failing trace is kept in its smallest form and runs again in every later
  run.

  For a bug fix, show the symptom on the unfixed build with its failing input. Repeat it only when
  intermittent or unclear. Add a regression check that fails for that input before fixing the bug. Show the
  same input passing on the same path after the fix. EP-3102 runs these steps inside the unit loop.
gui_related: true
gui_classification_reason: The visual route checks exact picture parity and real style consumers.
depends_on: [ATS-003, PWIZ-120]
unblocks: []
acceptance_criteria:
  - "Add a new parser or data format, change an existing one, and change which records an existing surface returns, such as making a date filter's end date exclusive. Inspect each run's evidence. It shows property-based and fuzz checks using generated inputs under each requirement's route."
  - "Run a promised unchanged restyle on the frozen viewport, theme, data, scale and fonts. The comparison receipt shows an exact image match and passing checks through the real style consumers. A pixel mismatch, a failed consumer or evidence TCME-009 rejects fails the claim."
  - "Compare a speed claim on both builds. The report records the workload and measure, baseline variation first, alternating runs with equal completed work, flat measures and an inconclusive result for a difference inside the variation."
  - "Run the named retry case on a deliberately broken variant and on the fix. The evidence pairs the deterministic replay of that order with the code counterexample check, which fails on the broken variant and shows one commit on the fix."
  - "Promise that no order of two workers ever gives one job two owners. A single replayed order is refused as evidence. A bounded model check with written bounds, fairness and assumptions finds the bad order in a broken variant. That order fails on the real code, stays as a test and passes on the fix. A script without such a promise plans neither."
  - "In a planned replay, drop the connection halfway and swap two steps. Two runs of the recorded trace give the same failure. Its smallest form runs again in the next run and passes on the fix."
  - "Fix a bug and inspect the paired receipts. They show the unfixed symptom and a failing regression check on its input, followed by the same path and input passing on the fix. Any repeat of the initial symptom has an intermittent or unclear result to explain it."
validation_surfaces:
  - "python3 scripts/pm-plan-index.py validate"
risk_class: weak_test_oracle
reasoning_tier: high
context_scope: worknode_test_binding
implementation_surfaces: [Plans/Automated_Testing_System.md, Plans/Test_Capture_and_Motion_Evidence.md, Plans/Executor_Protocol.md]
node_compile_hint: {mode: worknode_test_binding_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md#DL-2615"
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A9, earlier edition SHA-256 96261ae74bc0350dd8fe0c9fab1640df34ce9ac0c8139164371597cba8b7f1df, evening edition SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "pm-mail 1202203048 (pm7-build, 2026-12-02): owner split"
preserved_exact_tokens:
  - "Test Strategy v2"
  - "property-based"
  - "exact picture match"
  - "inconclusive"
  - "bounded model check"
  - "deterministic replay"
  - "same input"
negative_constraints:
  - "Do not run heavy testing on an item without a matching risk or claim under this strategy."
  - "Do not claim a speed win from a difference inside the unchanged build's variation or from unequal completed work."
  - "Do not substitute a model result for the real counterexample test."
  - "Do not accept one replayed order for a promise about every order."
owner_hints: [Plans/Automated_Testing_System.md, Plans/Test_Capture_and_Motion_Evidence.md, Plans/Executor_Protocol.md, Plans/Planning_Wizard.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Automated_Testing_System.md#ATS-003, ContractName:Plans/Automated_Testing_System.md#ATS-405, ContractName:Plans/Planning_Wizard.md#PWIZ-120, ContractName:Plans/Test_Capture_and_Motion_Evidence.md#TCME-009, ContractName:Plans/Executor_Protocol.md#EP-3102

### ATS-404 - Honest results for what Puppet Master builds

```yaml
plan_unit_id: ATS-404
unit_type: requirement
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: >-
  Use the ATS-001 test result owner and the ATS-026 TestRunReceipt under ATS-027. Every user-facing rollup
  keeps failed, cancelled, inconclusive and skipped distinct, from WorkNode to feature to summary. Carry the
  canonical ATS-026 receipt with its ATS-027 status through the Executor handoff and all result projections.
  Before enabling this route, its companion must bind that canonical receipt or a lossless reference to it and
  prove that cancelled and inconclusive survive the handoff separately. A missing required capability follows
  ATS-402 and the ATS-004 blocker path, which keeps the WorkNode blocked. Keep the check and ordinary WorkNode verification non-passing, and report the check's own
  outcome apart from the work's current state. A valid ATS-005 testing_policy_override that names the exact
  affected work does not complete it by itself. Only once the rest of the work is done, its other checks have run
  and its acceptance dispositions are recorded, mark the affected work
  completed_with_approved_verification_exception as ATS-005 requires, and project that as the separate completion
  disposition in the WorkNode, feature and summary. A Goal-bound Workflow reports its own exception decision under
  EP-1120. Preserve the actual check status and exclude the unrun check from every passed count. If the capability
  becomes available first, the check runs on the ordinary path and its own result decides the work. If the work is
  cancelled, report it as cancelled under ATS-027, with the check still holding no passing evidence.
  EP-101 owns the Executor intake and EP-012 owns the verified transition. The user-project gate uses these
  results under PG-062.

  Keep raw captures and logs and the files derived from them, including any frame sheets. The TestRunReceipt
  links both kinds of evidence to the exact tested commit. For a project not under Git (Plans/FileSafe.md#F2-190),
  that commit means the fixed identity of the tested source and build, such as their hashes, as PWIZ-128 says. Use
  TCME-009 for visual and motion provenance.

  When harness or selector drift causes a check to miss its target, record the harness cause separately from
  a product bug. Leave the product outcome unverified and rerun the check after the harness is repaired.

  Give the user one plain summary of the actions taken, their results, and which checks did not run and why,
  as PWIZ-128 requires.

  The summary of a feature also lists what the plan left open and the writer of its requests settled
  (Plans/Plan_To_Node_Compilation.md#PNC-042): each answer in plain words, with its reason, as the accepted request
  holds it. The answers about what an input means and about a name, an address or a message come first, because a user
  can notice them. The others open on request, so none is hidden. The list asks nothing and holds nothing up. A user
  who wants one of them different says so, and that is a change of the plan like any other
  (Plans/Planning_Wizard.md#PWIZ-005). A choice about the product never stands there, because the acceptor sends it
  back to planning before a builder starts (Plans/Plan_To_Node_Compilation.md#PNC-043).
gui_related: false
gui_classification_reason: Defines what existing user-facing surfaces report. It adds no window of its own; in the summary of a feature some answers open on request.
depends_on: [ATS-001, ATS-004, ATS-026, ATS-027, ATS-402, PWIZ-128, EP-1120, ATS-005]
unblocks: []
acceptance_criteria:
  - "Remove a required UI capability and run the affected WorkNode. The TestRunReceipt, feature result and summary show the capability gap and the WorkNode remains in non-terminal blocked state. Repeat with a valid ATS-005 testing_policy_override recorded for that check. The WorkNode stays blocked until the rest of its work is done, its other checks have run and its acceptance dispositions are recorded. Then the exception completion disposition is visible in the WorkNode, feature and summary, while the unrun check remains non-passing, appears in no passed count, and the ordinary verified transition is never taken on its strength. In a separate blocked run, restore the capability before an exception is used and observe the accepted check run on the ordinary path. In another, cancel the waiting work and verify the summary shows cancelled work, an item without passing evidence and zero passes from that check."
  - "Produce failed, skipped, cancelled and inconclusive checks in one build. Each status stays distinct in the WorkNode, feature and user summary, and none counts as passed."
  - "Collect raw captures and logs and derive a frame sheet. The receipt resolves the raw and derived artifacts to the exact tested commit."
  - "Break only a harness selector and run the check. The result records harness drift and leaves the product outcome unverified. Repair the selector and show the check running again before reporting a product outcome."
  - "Run passing checks for two distinct acceptance-item IDs at the same build with the same observed value. Compare their receipts with the user's plain summary. Both items are shown working, and each resolves by its ID to its own action, result and proof at that build. Include an unchecked item alongside a passing gate. The summary lists that item and every other unrun check with its reason and attributes passing evidence only to the items whose checks passed."
  - "The plan does not say what an empty phone number in the file of members means, and the writer settles that it adds a member without a phone. The summary of the feature says so in plain words with the writer's reason, asks nothing, and the feature is done without an answer. Which file holds the builder's own tests opens only on request. Wrong: the user meets the member without a phone first and finds no word about it, or gets a question. An answer the plan itself gives is not on the list."
validation_surfaces:
  - "python3 scripts/pm-plan-index.py validate"
risk_class: test_status_false_positive
reasoning_tier: high
context_scope: cozy_shelves_test_status_enum
implementation_surfaces: [Plans/Automated_Testing_System.md, Plans/Test_Capture_and_Motion_Evidence.md, Plans/Progression_Gates.md, Plans/Executor_Protocol.md]
node_compile_hint: {mode: cozy_shelves_test_status_adjudication, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md#DL-2615"
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A12, earlier edition SHA-256 96261ae74bc0350dd8fe0c9fab1640df34ce9ac0c8139164371597cba8b7f1df, evening edition SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "pm-mail 1202203048 (pm7-build, 2026-12-02): owner split"
  - "Second reading of plan change B, 2026-12-23, point 15 (/mnt/Cursor/PM-Experiments/worknode-integration/handoff/stack2022/change-b/read-2/RULINGS-2.md)"
preserved_exact_tokens:
  - "TestRunReceipt"
  - "failed"
  - "cancelled"
  - "inconclusive"
  - "skipped"
  - "blocked"
  - "exact tested commit"
  - "harness or selector drift"
negative_constraints:
  - "Do not infer a product verdict from a harness fault."
  - "Do not report a missing required capability as a successful completion."
  - "Do not let a derived file replace the raw evidence it came from."
owner_hints: [Plans/Automated_Testing_System.md, Plans/Test_Capture_and_Motion_Evidence.md, Plans/Progression_Gates.md, Plans/Executor_Protocol.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Automated_Testing_System.md#ATS-001, ContractName:Plans/Automated_Testing_System.md#ATS-004, ContractName:Plans/Automated_Testing_System.md#ATS-026, ContractName:Plans/Automated_Testing_System.md#ATS-027, ContractName:Plans/Automated_Testing_System.md#ATS-402, ContractName:Plans/Executor_Protocol.md#EP-012, ContractName:Plans/Executor_Protocol.md#EP-101, ContractName:Plans/Progression_Gates.md#PG-062, ContractName:Plans/Test_Capture_and_Motion_Evidence.md#TCME-009, ContractName:Plans/Planning_Wizard.md#PWIZ-128, ContractName:Plans/Planning_Wizard.md#PWIZ-005, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-042, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-043, ContractName:Plans/Executor_Protocol.md#EP-1120, ContractName:Plans/Automated_Testing_System.md#ATS-005, ContractName:Plans/FileSafe.md#F2-190

### ATS-405 - Heavy practices stay off by default

```yaml
plan_unit_id: ATS-405
unit_type: requirement
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: >-
  Apply PWIZ-122 to the build. Swarms of agents fuzzing one build, rival-build arenas, merging on silence,
  large skill bundles for user agents, a formal proof or a full video pass for every small change, extra
  bots or dashboards, and moving untouched old code into new folders stay off by default.

  Run optional testing for named work when the plan records the user's choice and its cost under PWIZ-122,
  or when the plan records an ATS-403 or ATS-406 route for that item. A small task uses a lean brief and the
  cheapest proof that matches its risk. Preserve every required
  approval. The evidence requirement for blocking Auditor findings in MS-200 still applies.
gui_related: false
gui_classification_reason: Defines task and proof defaults without adding a user interface.
depends_on: [PWIZ-122, ATS-403]
unblocks: []
acceptance_criteria:
  - "Run a small user task with no risk route or user request for extra testing. Its brief and run evidence show only the cheapest proof that matches the risk. Inspect the run setup and repository changes for a swarm, skill bundle, arena, full video, proof obligation, extra bot, dashboard, watcher or store, an integration branch per feature, or a move of untouched code. None was introduced."
  - "Put the small task behind a required merge approval and leave the approval pending. The progression record shows it waiting and no merge takes place."
validation_surfaces:
  - "python3 scripts/pm-plan-index.py validate"
risk_class: weak_test_oracle
reasoning_tier: high
context_scope: worknode_test_binding
implementation_surfaces: [Plans/Automated_Testing_System.md, Plans/Models_System.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: worknode_test_binding_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md#DL-2615"
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A item A13, earlier edition SHA-256 96261ae74bc0350dd8fe0c9fab1640df34ce9ac0c8139164371597cba8b7f1df, evening edition SHA-256 9cf5eab7ec64ab3a746251861c6cacdf2ba3fd0e4b51626054c5f5d34c7659b0"
  - "pm-mail 1202203048 (pm7-build, 2026-12-02): owner split"
preserved_exact_tokens:
  - "off by default"
  - "lean brief"
  - "cheapest proof"
  - "required approval"
negative_constraints:
  - "Do not infer permission to merge from silence."
  - "Do not enable a heavy practice for an unrelated task because it was used on a named item."
owner_hints: [Plans/Automated_Testing_System.md, Plans/Planning_Wizard.md, Plans/Models_System.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Planning_Wizard.md#PWIZ-122, ContractName:Plans/Automated_Testing_System.md#ATS-403, ContractName:Plans/Models_System.md#MS-200

### ATS-406 - Eight practices a plan can call for, each with its trigger, check, cost and switch

```yaml
plan_unit_id: ATS-406
unit_type: requirement
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: |-
  This unit owns eight practices for the projects Puppet Master builds. The plan records which of them apply under Plans/Planning_Wizard.md#PWIZ-134. The user picks no technique and answers no technical question.

  Rules for all eight:
  - Trigger. A practice runs only for a requirement or change that meets its trigger. A requirement without a trigger records none. When the facts behind a trigger are unknown, discovery (ATS-002) settles them or the plan names the gap. Unknown never means not needed.
  - Tool. Use the project's own tool first and install one only under ATS-007, with its version pinned. When a language has no usable tool, the check reports not run with that reason and takes ATS-004's route.
  - Result. Each check reports through ATS-026 and ATS-027. Time or memory used up gives inconclusive. A tool that crashed, was missing or never started gives not run. Neither counts as passed. A triggered check that fails or could not run holds its unit under ATS-004, like any accepted check.
  - Time. The times below are defaults per unit of work. The plan may set another number with its reason.
  - Switch. Each practice is a testing capability family under ATS-008 with Auto, On and Off, for all projects or for one. Auto follows the trigger. On also runs it wherever the project gives it something to check, trigger or not. Off keeps it from running, holds nothing and shows "turned off" in the plan review and in the feature's summary, never a pass. For the two practices marked "off until asked", Auto runs them only for work the user named, and On is the user's request for all work of that project they apply to. The settings page says so: the help of these two rows begins with "Runs only for work you name", and a help text that stands for all eight never says that Automatic runs them where the work calls for it. Either way the cost is recorded under PWIZ-122. The switches are the rows planning.testing.cap-structured-edits, planning.testing.cap-version-compare, planning.testing.cap-wrong-versions, planning.testing.cap-solver, planning.testing.cap-machine-proof, planning.testing.cap-runtime-rules, planning.testing.cap-action-trace and planning.testing.cap-step-release of Plans/settings_inventory.json, in the order of the list below.
  - What the user sees. One line per practice that applied, in the Testing topic of the plan review and in the feature's summary: what was checked, what came out, how long it took. Practices that did not apply add no line.

  1. Changing code by its structure.
  Applies to: any project, when a unit makes the same change to a name, a call or an import in more than three files.
  How: the language's own rename or syntax-tree tool makes the change. Search and replace on text does not.
  Holds it: after the change, the compiler or language server finds no use of the old name, including uses under another name and nested calls. A different symbol with the same name and the same words inside a string are unchanged. Running the tool again changes nothing. A file it could not read is listed.
  Time: up to 2 minutes. Default: Auto.

  2. Comparing two versions.
  Applies to: any project, when a unit replaces code whose results must stay the same (a rewrite, a port, a faster path), or when the user names a reference to match.
  How: both versions get the same inputs, the edges of every range included. The old version comes from the unit's base commit.
  Holds it: every difference fails unless the plan lists it as intended. The comparison may not call code the two versions share for the part being compared. A shared helper there makes the result inconclusive.
  Time: up to 2 minutes. Default: Auto.

  3. Breaking the code on purpose.
  Applies to: a contract that is risky under PWIZ-111, when a unit changes one of its rules.
  How: someone other than the builder picks up to 20 small wrong versions of the changed rule. The unit's accepted checks run on each.
  Holds it: every wrong version must fail a check for the reason that names the changed rule. One that survives means the check is too weak, and it goes back through PWIZ-124's acceptance. A version that behaves the same as the right one is listed with the reason and an example input that was tried. Versions that did not build or ran out of time are counted apart and prove nothing.
  Time: up to 5 minutes. Default: Auto. A run over the whole project starts only when the user asks for that run, whatever the switch says.

  4. Having a solver look for a counterexample.
  Applies to: a promise about every possible value, such as a price, a limit, a permission or a schedule, that the plan names as costly to get wrong.
  How: the plan states what must be true before and after. A solver such as Z3 searches for values that break it.
  Holds it: values found become a failing test on the real code before the fix and stay in the suite. The solver must also show that the starting conditions can be met at all, since impossible conditions make every promise look true. The code checks those starting conditions where the values come in. An answer of unknown is inconclusive.
  Time: up to 5 minutes. Default: Auto.

  5. A machine-checked proof.
  Applies to: a promise the user names, in any project. Off until asked.
  How: a proof tool such as Lean or Coq checks the complete proof.
  Holds it: the check fails on a proof with an open step, on an assumption the plan does not list, and on a proof whose statement, assumptions or matching code changed since it ran. A test on the real code goes with it, because a proof about a model says nothing about code that differs from the model.
  Time: hours to days. The plan names the estimate before the user decides.

  6. Rules checked while the program runs.
  Applies to: a program with a contract that is risky under PWIZ-111 because of its states, its writers or its saved data.
  How: the shipped program itself checks the rules the plan names, at the place that changes the state. A violation stops that one operation, keeps the saved data as it was, tells the user plainly that the action did not happen, and writes one log line without private content. The rules stay on in every replay and generated-input run the plan has, and a violation there fails that run.
  Holds it: a check drives a forbidden change on the build made the way it ships and sees the refusal and the unchanged data after reopening. The same action done legally succeeds.
  Time: under 1 minute to check. While running, the plan states the most it may add to the action and the check measures it. Default: Auto.

  7. Following one action through the program.
  Applies to: a program where one user action crosses a network, a process or a background job. Not for a script, a library or a program that does everything in one process.
  How: every log line of one action carries the same id across those borders. Lines name the step, its order, its outcome and its time. They hold no passwords, keys, message text or personal data. They stay on the user's own systems and are deleted after 7 days unless the plan records another choice. Beside the lines, the program counts for each step how often it ran, how often it failed and how long it took. The plan states the most that logging and counting may add to the action.
  Holds it: a check makes one action fail and finds each step by its id, in order, with exactly one effect. A second action at the same time stays apart. A planted secret does not appear anywhere in the log. The counts match what happened, and the measured cost stays within the plan's number.
  Time: under 1 minute to check. Default: Auto.

  8. Releasing in steps.
  Applies to: a hosted service or an app that people already use and that can send different users different versions. Off until asked. Plans/Planning_Wizard.md#PWIZ-134 says when the plan asks.
  How: a switch in the product turns the new behaviour on for a first group. The plan names the group, the number that says it is healthy, how long to watch, and who may continue. Each switch has an owner, a safe default and an end date.
  Holds it: checks run with the switch on and off. A deliberately unhealthy first group stops the release and returns to the last good version with data written in between still readable. A healthy group continues only with the approval the plan names. A switch past its end date fails the gate until it is removed or renewed.
  Time: about 1 minute for each path, plus the watching time the plan names.
gui_related: true
gui_classification_reason: Adds one line per applied practice to the existing Testing topic and feature summary, and families to the existing ATS-008 settings.
depends_on: [DL-2640, ATS-002, ATS-004, ATS-007, ATS-008, ATS-026, ATS-027, PWIZ-111, PWIZ-122, PWIZ-124]
unblocks: [PWIZ-134, PG-063]
acceptance_criteria:
  - "Rename a function used in five files, once under an import alias and once in a nested call, beside an unrelated function of the same name and a string holding the name. The check passes with both left alone and a second run that changes nothing. Leave one aliased call behind and the check fails and names it."
  - "Replace a discount function with a faster one that differs only at the upper limit. The comparison fails and names that value. A replacement with equal results passes. Let both versions call the same limit helper and the result is inconclusive."
  - "Weaken the tests of a risky rule so that one wrong version survives. The check fails and names that version. Strengthen the test and it fails that version for the named reason, while the unchanged build passes."
  - "Give the solver a wrong limit and receive values that then fail a real test. Give it a correct limit and it passes. Contradictory starting conditions, an unknown answer and a used-up time limit each give no pass."
  - "Submit a proof with an open step, one with an unlisted assumption and one older than the code it describes. Each fails. The complete current proof passes under its listed assumptions."
  - "On the shipped build, drive a forbidden state change. The program refuses it, tells the user and keeps the saved data. The legal change succeeds within the time the plan allows. Let a generated-input run reach the forbidden state: that run fails and names the rule."
  - "Make one of two simultaneous requests fail in a background job. Its id finds every step in order with one effect, the other request stays apart, a planted secret is absent, and the counts show one failure. Logging that costs more than the plan's number fails the check."
  - "Release to an unhealthy first group. The release stops and the earlier version reads the data written meanwhile. A healthy group continues only after the named approval. A broken off path and an expired switch each fail."
  - "Plan a one-file script with no trigger. The plan and summary show no line for any of the eight and no tool is installed. Turn one practice off for one project: that project shows it as turned off and never as passed, and a second project keeps its own setting."
  - "Open the settings page with the eight practices. The proof by a computer and releasing in steps say that they run only for work the user names, and the solver says nothing of the kind. Wrong: one help text for all eight says that Automatic runs a practice where the work calls for it, and a user waits for a proof nobody will start."
  - "Set releasing in steps to On for a hosted service that people already use. Every release of that service plans it, with its cost. With Auto, only the release the user named plans it, and a command-line tool plans none under either."
validation_surfaces:
  - "python3 scripts/pm-plan-index.py validate"
risk_class: weak_test_oracle
reasoning_tier: high
context_scope: worknode_test_binding
implementation_surfaces: [Plans/Automated_Testing_System.md, Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: worknode_test_binding_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md#DL-2640"
  - "/mnt/Cursor/share/t3-code/2026-12-15-quality-defaults/README.md, rows Q03, Q12, Q14, Q16, Q17, Q18, Q20 and Q21; SHA-256 71f54d2a51b36406f4cb59d5e800781c699b604aa7274125a9fa8889f6aa9f91"
preserved_exact_tokens:
  - "off until asked"
  - "Runs only for work you name"
  - "turned off"
  - "inconclusive"
  - "not run"
negative_constraints:
  - "Do not run one of the eight on work without its trigger or the user's request."
  - "Do not count turned off, not run or inconclusive as passed."
  - "Do not ask the user to choose a technique."
  - "Do not send a project's logs outside the user's own systems by default."
owner_hints: [Plans/Automated_Testing_System.md, Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2640, ContractName:Plans/Automated_Testing_System.md#ATS-002, ContractName:Plans/Automated_Testing_System.md#ATS-004, ContractName:Plans/Automated_Testing_System.md#ATS-007, ContractName:Plans/Automated_Testing_System.md#ATS-008, ContractName:Plans/Automated_Testing_System.md#ATS-026, ContractName:Plans/Automated_Testing_System.md#ATS-027, ContractName:Plans/Planning_Wizard.md#PWIZ-111, ContractName:Plans/Planning_Wizard.md#PWIZ-122, ContractName:Plans/Planning_Wizard.md#PWIZ-124, ContractName:Plans/Planning_Wizard.md#PWIZ-134

### ATS-407 - The basic checks every project gets with its first unit of work

```yaml
plan_unit_id: ATS-407
unit_type: requirement
status: accepted
owner_doc: Plans/Automated_Testing_System.md
canonical_text: |-
  Every project Puppet Master builds or changes gets seven basic checks with its first unit of work, before any unit that adds a feature. The user asks for nothing and picks no tool. This unit owns the seven. ATS-406 owns the practices that wait for a trigger.

  Rules for all seven:
  - Where they apply. To every project with program code, a single script included. A check that has no meaning in a language, such as types in a shell script, shows as not applicable with that reason. A language or a job without a usable tool shows as a named gap. Neither counts as passed.
  - Tool. The tool that already does the job in the project stays, with its settings and its command. Only a missing job gets a tool, under ATS-007, with its version pinned. Which tool serves which language is a table the setup reads. No rule here depends on one language.
  - Result. Each check reports through ATS-026 and ATS-027 with the commit it ran on, or the fixed identity PWIZ-128 gives a project not under Git, the tool and its version, what it found, and its time. The settings, excuses and old faults it is judged by come from the base commit, with the two exceptions Plans/Progression_Gates.md#PG-063 pair 3 names: an approved edit, and what this setup adds. A tool that is missing or crashed, and a check over its time, did not pass.
  - Hold. A unit is complete only when every basic check it needs has passed on its final commit, or on the fixed identity PWIZ-128 gives a project not under Git. Otherwise ATS-004 holds it. A check that is off or not applicable holds nothing. A check whose tool is missing holds its unit, and ATS-004 and ATS-005 say how such a hold ends.
  - Switch. Each check is a testing capability family under ATS-008 with Auto, On and Off, for all projects or for one. Auto runs it as described here. Off keeps it from running. With planning.testing.cap-check-setup off the setup adds no tool and no setting. It still lists the old faults that the project's own tools find. A check on Auto without a tool then counts as turned off, and one on On without a tool blocks or asks as ATS-008 says. A check that is turned on later lists its old faults before the next unit starts. A check that is off is named "turned off" in the plan review, in the project's settings and in every feature's summary, and never shows as passed. The switches are the rows planning.testing.cap-types, planning.testing.cap-lint, planning.testing.cap-format, planning.testing.cap-import-borders, planning.testing.cap-locked-packages, planning.testing.cap-fast-full-run and planning.testing.cap-check-setup of Plans/settings_inventory.json, in the order of the list below.
  - What the user sees. One line in each feature's summary with how many checks ran, what failed and what is off. Details open on request. A failure names the check, the file with its line, and what to do.

  1. Types. The language's own type check runs in its strict mode on new and changed code. In that code, a closed set of states, such as open, paid and sent, is one closed type, and code that acts on it handles every case. A value with limits, such as a percentage, is made in one place that checks the limits. What comes in from outside, such as a form, a file or another program's answer, is checked before it becomes such a value. The exact limit is accepted, and the first value beyond it is refused. The unit's tests try both. A script without such a state or value owes none of this.
  2. Lint. Rules that find real faults, such as an unawaited save, an unused result or code nothing calls. A name used from outside, such as a command or a published function, is listed once and is not a fault. A rule that is only taste stays off.
  3. Format. One formatter with one setting. It changes the layout of files a unit touches and never reformats the rest of an existing project.
  4. Import borders. A part is a folder the plan or the setup records as one, such as a feature or a shared library. A project nobody divided is one part. A part is reached only through its public entry, also when the import passes through another file. Two parts never import each other in a circle, also not through their public entries. Where the plan or the setup records who may use whom, an import the other way fails. In an existing project the circles and wrong-way imports already there are listed as old faults. A package that is used but not declared, or declared but not used, fails. Where Plans/Planning_Wizard.md#PWIZ-118 gives the project walls, this check enforces those walls. A project with one part has only the package half.
  5. Locked packages. Every package has an exact version in the lock file its own package manager writes. A fresh copy installs from that file alone and then needs no network for the other checks. A new package is named in the feature's summary. The version of the compiler or runtime is pinned too, in the file the language's own tool reads. A run on another version fails and names both. A language whose tool reads no such file names the version it ran on in the result.
  6. Fast run and full run. The fast run holds the checks a change needs and takes up to 2 minutes. The full run holds all of them, builds from a fresh copy and takes up to 25 minutes. Work in progress uses the fast run. Completion needs the full run. The plan may set other times with its reason. A check left out of a fast run is not run, and the result says so. A fast run reuses an earlier result only while everything that result depends on is unchanged, the settings, the lock file and the tool versions included. The full run reuses none. Both report their time and the most memory they used, and a limit the plan sets for either holds.
  The full run works in a folder of its own that is deleted afterwards, with a clock, a language and a region the run sets. It uses test data and test accounts and never opens the user's real data or profile. Where the project builds something to hand out, such as a program or a package, the full run builds it twice in separate folders, the second time with another date and time, and compares. A difference fails unless the plan names it with its reason, such as a signature. A script that builds nothing compares nothing.
  7. Setup. The project's first unit of work adds the checks above. It is complete when the full run passes in a fresh copy, one fault planted for each check is refused by that check, and the project's own commands answer as before. Running it a second time changes nothing. A language that comes into the project later gets its setup in the unit that brings it, and that unit is complete under the same rule.
  A project with a build server also runs the same full-run command there, on the exact commit, and completion then needs that result too, except for a commit the user has yet to send online by hand. A server job that already runs the command stays as it is. Otherwise the plan review offers one such job and asks nothing. Its file is written only when the person turns on planning.testing.github-actions-template. For a build server that switch does not cover, the offer shows the command to run there. Until the job exists, the summary shows the server run as turned off, which is no pass and holds nothing. A project without a build server shows it as not applicable.
  The server can only run a commit it has, and no check sends one there by itself. Where the server never gets the commits, because branching.worktrees.push-behavior is never or because pushing is forbidden for the project, the summary shows the server run as turned off, with that reason. It is no pass and holds nothing, and the full run on the user's own computer decides. When the server gets commits again, its run counts again from the next unit on. A server of the user's own that gets the commits in another way runs and counts as usual.
  Where commits go online only when the user sends them, because branching.worktrees.push-behavior is manual, a unit whose commit the server does not have yet is complete after the full run on the user's own computer. The summary says that the build server has not checked it yet, which is no pass. When the user sends commits, the server runs on the last one, and that one run counts for every unit whose commit is part of it, that was finished since commits go online by hand and that has no passed server run yet. When it passes, the line of each of these units says so and names the commit that was run. When it fails, none of them is opened again. Each shows the server run as failed, with that commit, the check, the file and its line. Nobody guesses which of them made the fault: one new unit finds the cause and repairs it, and the fault never goes onto the list of old faults.
  The new unit comes into the plan through a successor version (Plans/Plan_To_Node_Compilation.md#PNC-015), the same way a fault goes that a test finds in an owner already built (PNC-038). Its PlanDiffImpactReport decides about the units that stand on that commit: one that has not started, or is at work, goes on only where its dependencies and the files it changes show that the fault does not touch it. Every other one waits for the repair.

  A new project has no old faults, so its first full run is clean. In an existing project the setup lists the faults it finds and repairs none on its own. A difference between the two builds has no line, so it is listed by the built file it is in. PG-063 pair 9 says when a fault counts as old, and pair 13 how a project's own prompts and model rules are tried on examples nobody saw. The summary says how many are left. A project without tests gets one test that starts the real program or loads its public part.
gui_related: true
gui_classification_reason: Adds one line to the existing feature summary and seven families to the existing ATS-008 settings.
depends_on: [DL-2640, ATS-002, ATS-004, ATS-007, ATS-008, ATS-026, ATS-027, PWIZ-118, PWIZ-128]
unblocks: [PWIZ-134, PG-063]
acceptance_criteria:
  - "Start a new project in each supported language. Before its first feature unit, the full run passes in a fresh copy. Plant one fault for each check: a wrong type, an unawaited save, a misplaced indent, an import into another part's inner file, an undeclared package, and a changed version outside the lock file. Each run fails, names that check with the file and line, and no other check changes its answer."
  - "Set up an existing project that has its own linter, its own test command and three old faults. Its linter, settings and commands are unchanged. The three faults are listed and the full run passes. A fourth fault of the same kind fails."
  - "Run setup twice. The second run changes no file."
  - "Turn format off for one project. Its plan review, settings and next summary show format as turned off and not as passed. A second project still runs it."
  - "Set up a project of shell scripts. Types shows as not applicable with its reason, the checks that exist for the language run, and the summary counts neither as passed without a run."
  - "Remove one tool, and let another run past its time. Neither check passes, and the unit stays open until both have run."
  - "Cut the network after the packages are installed from the lock file. All other checks still give the same answers."
  - "Add an order status with three states and a percentage from 0 to 100. Leave one state unhandled and the type check fails with the place. 100 is accepted. 101 is refused, typed in a form or read from a file, before any other code uses it."
  - "Let two parts import each other through their public entries. The check fails and names both imports. With one direction left it passes. Where the setup records that the screen may use the store, an import from the store to the screen fails."
  - "Run on another compiler version than the pinned one. The run fails and names both versions. Put the time of day into the built program: the two builds differ and the full run fails. When a signature the plan names is the only difference, it passes. Afterwards the run's folders are gone and the user's profile is unchanged."
  - "Change the lock file after a fast run. The next fast run reuses no result that depends on it."
  - "Turn lint off and take the format tool away. Lint holds nothing and format holds the unit. Bring in a second language with a later unit. That unit sets up the checks for it and is not complete before they pass."
  - "Turn setup off in a new project and leave lint on Auto: no tool is added, and lint shows as turned off and holds nothing. In a project with its own linter it still runs and holds the unit."
  - "An existing project has its own linter and three old lint faults. With setup off and lint on Auto the three are listed, the first unit passes, and a fourth fault of the same kind fails. Later format goes from Off to Auto: its old faults are listed before the next unit, and no unit is held by them. Wrong: the linter holds a unit for a fault that was there before."
  - "On a project with a build server and the workflow switch off, no server file is written and the summary shows the server run as turned off. Turn the switch on: one job runs the full-run command on the exact commit, and its failure holds a unit that is not complete yet. A project without a build server shows not applicable."
  - "A project has a build server with the job, and its commits never go online, so the server never gets them. The unit is complete after its own full run, and the summary shows the server run as turned off because commits are not sent online. Wrong: the unit waits forever for a result that cannot come, or a check pushes the commit to get one. With commits going online after each merge, a failed server run holds the unit as before. So does one of a server in the user's own house that takes the commits from the project folder."
  - "Commits go online by hand. A unit passes its own full run while its commit is still only on this computer: it is complete, and its summary says that the build server has not checked it yet. After eight such units the user sends all commits at once, and the server runs on the last one. It passes: the line of all eight says so and names that commit. It fails: all eight show the fault with that commit, the check, the file and its line, they stay complete, and one new unit repairs it. When the server passes on the repaired commit, the line of all eight says so. Wrong: a unit stays open until its commit is sent, seven lines still say not checked yet after the run, or one of the eight is named as the cause by a guess. A unit whose commit the server already has still waits for its result."
  - "A project never sent its commits online and finished three units. Then the user changes the setting to sending by hand, finishes two more and sends everything. The server's run counts for the two. The three keep their line, that the server run was turned off because commits were not sent online. Wrong: a fault the server finds is shown on the three as well, although their work was finished without a server."
  - "The server finds a fault in the check of an address. A unit that calls this check has not started, and a unit for a page that uses nothing of it is at work. The first waits for the repair, the second goes on. Wrong: both stop, or the first is built on the fault."
validation_surfaces:
  - "python3 scripts/pm-plan-index.py validate"
risk_class: test_gap_escape
reasoning_tier: high
context_scope: worknode_test_binding
implementation_surfaces: [Plans/Automated_Testing_System.md, Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
node_compile_hint: {mode: worknode_test_binding_contract, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md#DL-2640"
  - "/mnt/Cursor/share/t3-code/2026-12-15-quality-defaults/README.md, rows Q01, Q04, Q05, Q06, Q23, Q24 and Q26; SHA-256 71f54d2a51b36406f4cb59d5e800781c699b604aa7274125a9fa8889f6aa9f91"
  - "Jared, 2026-12-23, about 4:11 PM EST, in chat to the program lead: \"yes to all\". Option A of the card two-plan-gaps (/mnt/Cursor/agent-reports/v1/writers/1070ti.codex-worknode-synthesis/cards/1070ti.codex-worknode-synthesis--two-plan-gaps.json): a finished unit does not wait for the user to send its commit online."
preserved_exact_tokens:
  - "turned off"
  - "not applicable"
  - "not run"
  - "has not checked it yet"
negative_constraints:
  - "Do not replace a tool the project already uses for the same job."
  - "Do not reformat or repair files of an existing project that no unit touches."
  - "Do not count turned off, not applicable, not run or a named gap as passed."
  - "Do not ask the user to choose a tool."
  - "Do not write a build-server file the user did not switch on."
  - "Do not push a commit to get a result from the build server."
  - "Do not show a commit the build server has not checked as passed there."
  - "Do not run a check on the user's real data or profile."
owner_hints: [Plans/Automated_Testing_System.md, Plans/Planning_Wizard.md, Plans/Progression_Gates.md]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2640, ContractName:Plans/Automated_Testing_System.md#ATS-002, ContractName:Plans/Automated_Testing_System.md#ATS-004, ContractName:Plans/Automated_Testing_System.md#ATS-007, ContractName:Plans/Automated_Testing_System.md#ATS-008, ContractName:Plans/Automated_Testing_System.md#ATS-026, ContractName:Plans/Automated_Testing_System.md#ATS-027, ContractName:Plans/Plan_To_Node_Compilation.md#PNC-015, ContractName:Plans/Planning_Wizard.md#PWIZ-118, ContractName:Plans/Planning_Wizard.md#PWIZ-128, ContractName:Plans/Planning_Wizard.md#PWIZ-134, ContractName:Plans/Progression_Gates.md#PG-063
