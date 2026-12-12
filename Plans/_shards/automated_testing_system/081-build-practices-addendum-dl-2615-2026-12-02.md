# Shard 081: Build practices addendum (DL-2615, 2026-12-02)

Source: `Plans/Automated_Testing_System.md`

Source lines: L16634-L16915

Source SHA256: `c7a236e75bbfa440689249be7468d86f7d81da6c47cbfc818e3f0277d959fc95`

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

  For one named costly concurrency or retry promise, pair a bounded model check or deterministic replay with
  a real counterexample test on the code.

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
  - "Run the named retry case on a deliberately broken variant and on the fix. The evidence pairs a bounded model check or deterministic replay with the code counterexample check, which fails on the broken variant and shows one commit on the fix."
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
gui_related: false
gui_classification_reason: Defines reporting semantics across existing user-facing surfaces and adds no interface.
depends_on: [ATS-001, ATS-004, ATS-026, ATS-027, ATS-402, PWIZ-128, EP-1120, ATS-005]
unblocks: []
acceptance_criteria:
  - "Remove a required UI capability and run the affected WorkNode. The TestRunReceipt, feature result and summary show the capability gap and the WorkNode remains in non-terminal blocked state. Repeat with a valid ATS-005 testing_policy_override recorded for that check. The WorkNode stays blocked until the rest of its work is done, its other checks have run and its acceptance dispositions are recorded. Then the exception completion disposition is visible in the WorkNode, feature and summary, while the unrun check remains non-passing, appears in no passed count, and the ordinary verified transition is never taken on its strength. In a separate blocked run, restore the capability before an exception is used and observe the accepted check run on the ordinary path. In another, cancel the waiting work and verify the summary shows cancelled work, an item without passing evidence and zero passes from that check."
  - "Produce failed, skipped, cancelled and inconclusive checks in one build. Each status stays distinct in the WorkNode, feature and user summary, and none counts as passed."
  - "Collect raw captures and logs and derive a frame sheet. The receipt resolves the raw and derived artifacts to the exact tested commit."
  - "Break only a harness selector and run the check. The result records harness drift and leaves the product outcome unverified. Repair the selector and show the check running again before reporting a product outcome."
  - "Run passing checks for two distinct acceptance-item IDs at the same build with the same observed value. Compare their receipts with the user's plain summary. Both items are shown working, and each resolves by its ID to its own action, result and proof at that build. Include an unchecked item alongside a passing gate. The summary lists that item and every other unrun check with its reason and attributes passing evidence only to the items whose checks passed."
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

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Automated_Testing_System.md#ATS-001, ContractName:Plans/Automated_Testing_System.md#ATS-004, ContractName:Plans/Automated_Testing_System.md#ATS-026, ContractName:Plans/Automated_Testing_System.md#ATS-027, ContractName:Plans/Automated_Testing_System.md#ATS-402, ContractName:Plans/Executor_Protocol.md#EP-012, ContractName:Plans/Executor_Protocol.md#EP-101, ContractName:Plans/Progression_Gates.md#PG-062, ContractName:Plans/Test_Capture_and_Motion_Evidence.md#TCME-009, ContractName:Plans/Planning_Wizard.md#PWIZ-128, ContractName:Plans/Executor_Protocol.md#EP-1120, ContractName:Plans/Automated_Testing_System.md#ATS-005, ContractName:Plans/FileSafe.md#F2-190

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
  or when the plan records an ATS-403 risk route for that item. A small task uses a lean brief and the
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
