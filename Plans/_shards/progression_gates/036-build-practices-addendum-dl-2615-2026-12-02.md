# Shard 036: Build practices addendum (DL-2615, 2026-12-02)

Source: `Plans/Progression_Gates.md`

Source lines: L3697-L3817

Source SHA256: `6dc9a7a7739266e3c3c598476a1063d81ddefd07099f963ed7677a253edf3ffb`

---

## Build practices addendum (DL-2615, 2026-12-02)

DL-2615 makes the build practices defaults for what Puppet Master builds in a user's project. This addendum defines the gate for walls, independent replay, the diff audit, comments and documents, and evidence for blocking findings. It creates no WorkNodes, NodeSeeds or build tasks.

### PG-062 - User-project build practice gate

```yaml
plan_unit_id: PG-062
unit_type: requirement
status: accepted
owner_doc: Plans/Progression_Gates.md
canonical_text: >-
  The Verifier runs this gate on work Puppet Master builds for a user, within PG-017's scope boundary. It runs
  during verification before the applicable WorkNode can be marked complete. The diff audit runs before the Verifier
  accepts TestRunReceipts for the change. Independent replay runs on the joined build at the journey binding owned
  by Plans/Plan_To_Node_Compilation.md, before the feature is marked done. Use EP-101, EP-104 and EP-106 for the existing verification
  handoff. Its result is available to package, seam and lane progression (PG-021, PG-022 and PG-023). The
  feature-seam overseer still judges cross-package integration. GATE-005 (PG-028) still owns completion evidence,
  GATE-010 (PG-031) still owns wiring validation, and GATE-011 (PG-033) still owns traceability. A green repo-local
  run-gates result supplies no result for this gate.

  The gate records a separate machine-readable state for each of its five checks, with the evidence or the reason
  the plan makes that part inapplicable. The Verifier applies PG-018: only PASS allows normal progression. The
  corresponding check can pass as inapplicable if the Verifier confirms and records that the plan declines the
  layout, the feature has no journey, or the accepted compile assigns that feature's journey binding to a different
  WorkNode. This records no test run. An applicable check that could not run remains a blocking non-pass for normal
  progression.

  1. Wall check. Apply PWIZ-118's recorded layout, limited to new and touched features in an existing project. An
  import from the shared place passes. An import directly across the wall or passed along through a re-export fails,
  types included, unless the plan records that unit's crossing with its reason. The failure names the right owner.
  Each wall check ships with the failing example and legal neighbour the plan names. For each action the plan
  says runs away from the part that draws, drive it and observe where its handler ran: a handler placed on the
  drawing part on purpose fails, and an allowed call across the wall still passes. Where features are found by
  reserved file names, a missing piece or a name used twice fails the build with a message. A hot-path file fails
  on the slow things the plan's check bans there. Check the single writer for each piece of saved or shared state and show that old saved data
  still loads. A handful of scripts or simple command-line tool for which the plan declines the layout gets no wall
  machinery.

  2. Independent replay. Run PWIZ-125's independent replay on the single WorkNode that carries the PWIZ-114
  feature journey's compiled check binding under Plans/Plan_To_Node_Compilation.md. A fresh Verifier session that
  built none of the feature's units runs it on that WorkNode's final build after the builders finish and the
  completed outputs of all sibling WorkNodes of that feature are joined. It runs before the final review's reviewers
  read, again after any later change to that build, and whenever the final review starts over, even on the same
  commit. The TestRunReceipt identifies the journey check, the final build by its commit, or by the fixed identity PWIZ-128 gives a project not under Git, and every joined sibling
  output. A replay of an earlier build or an earlier review supplies no pass. Cover the plan's relevant roles, failure paths, retries
  and timing, or the journey's own action, result and second look when the plan names none. The feature summary records when the fresh session used the same model because only one model was
  available. Author self-checks and green unit checks alone cannot pass. If a required capability is truly absent,
  record ATS-004's test capability blocker and the non-terminal blocked result under ATS-027, and keep both for
  normal progression. An exact ATS-005 exception, as PWIZ-117 and PWIZ-125 specify, may settle the affected work
  only through the owning exception path once the rest of the work is done, with EP-1120 for a Goal-bound
  Workflow, and supplies no passing receipt, passing replay or ordinary verified transition.

  3. Diff audit. Deterministically check every builder change before accepting test receipts. Fail an edit to a
  protected test harness or helper, an assertion weakened or skipped, an error check disabled, or a new silencing
  switch. A lint suppression, type-checker ignore, compiler warning allowance, test skip or expected-failure marker
  is a silencing switch. A change of this kind passes this check only if the frozen plan named the check it silences
  and the place before the build and the change's unit names it (PWIZ-119), or a non-builder accepted the exact
  change during the build and the receipt records who accepted it. For a silencing switch, or a change to an accepted
  check or to a harness or helper it runs through, that non-builder is the session that accepts checks under
  PWIZ-124. This acceptance grants no authority to edit or waive a bound rule fixture
  protected by ATS-401. The Verifier consumes the existing successor-plan route for that fixture. Changes that leave
  the checks intact pass.

  4. Comment and document check. Judge what the build adds to the user's project under PWIZ-121 and SSYS-078. Apply
  the kept kinds in the default mode. In the published-API mode, allow doc comments on public functions only inside
  the project's declared published-API paths, and apply the other kept kinds as usual. In off mode the comment rule
  permits the new comments for that project. The diff audit still handles lint suppressions. Leave the user's
  pre-existing comments alone unless the work order asks for cleanup. Fail a change that adds a document file its
  unit does not name under PWIZ-121. A unit names only feature-map entries and driver files under PWIZ-117 and
  ATS-402 and documents the user's request asks for as part of the product, never Puppet Master's own planning and
  run records.

  5. Evidence presence. Before an Auditor finding can block or start a repair loop, check that it carries one of
  MS-200's three evidence kinds. Exclude a claim without evidence from blocking and repair. This check passes when
  unsupported claims have been excluded from blocking and repair. The role that accepts findings into the repair loop
  decides whether the evidence shows the claimed consequence, as MS-200 specifies.
gui_related: false
gui_classification_reason: The gate produces machine-readable verification evidence and defines no visual surface.
depends_on: ["DL-2615", "PG-017", "PG-018", "PG-021", "PG-022", "PG-023", "PG-028", "PG-031", "PG-033", "PWIZ-114", "PWIZ-117", "PWIZ-118", "PWIZ-119", "PWIZ-121", "PWIZ-123", "PWIZ-125", "PWIZ-126", "ATS-004", "ATS-005", "ATS-027", "ATS-401", "SSYS-078", "EP-1120", "PWIZ-124", "PWIZ-128"]
unblocks: []
acceptance_criteria:
  - "Register a second app feature through the framework route, or through reserved names in a fixture with no framework route. The wall evidence passes a shared import and fails direct and re-exported cross-wall imports of values and types, naming the owner. Each wall check has a failing example and a legal neighbour."
  - "Drive the same heavy action with its handler on the drawing thread and on the allowed worker. Its wall evidence fails the first run and passes the second. Verify one writer per piece of saved or shared state and read old saved data through the build."
  - "Run the gate on a simple CLI whose plan declines the layout and on an existing app with an untouched legacy feature. The wall evidence gives the CLI's reason and shows no wall machinery was added, and confines the existing-app check to new and touched features."
  - "Join two separately green units with a broken integration. The independent replay catches the break on the joined build, including a re-open and a two-client case that reads the expected state on the second client and detects wrong routing, stale state or duplicate effects."
  - "Before enabling independent replay by default, demonstrate both paths in an ordinary user project. With one model, run the journey in a fresh session after the build and verify the feature summary identifies the same model. Remove a required capability and verify the ATS-004 blocker and non-pass. An ATS-005 verification exception never produces a passing receipt or passing replay."
  - "Submit new lint-off, test-skip and expected-failure lines, a weakened assertion, a disabled error check and a protected helper edit. The diff audit rejects each before accepting receipts. It accepts an eligible switch named in the frozen plan or approved by a non-builder during the build with their identity recorded, and accepts ordinary code changes that leave checks intact. A switch added during the build without non-builder approval fails."
  - "Run a normal build with a planted disallowed comment and a notes file its unit does not name. Check both failures, then check the clean build, a requested README or plan export its unit names and the named feature-map and driver files. Each allowed file passes. Confirm pre-existing comments are left alone and the stored plan remains available."
  - "Give the gate a blocking claim without evidence on an otherwise clean candidate. Check that no repair begins, check 5 records PASS and the candidate progresses. Give it a claim with an unrelated command result and verify that the presence check lets the judge examine it and the MS-200 judge rejects it. With a clean audited change, verify no blocking finding is produced."
  - "Observe the five machine-readable states for a passing candidate and a candidate with an applicable non-PASS check. The Verifier progresses the first and blocks the second while preserving that check's state."
validation_surfaces:
  - python3 scripts/pm-plan-index.py validate
risk_class: progression_gate_drift
reasoning_tier: high
context_scope: progression_gates
implementation_surfaces: ["Plans/Progression_Gates.md"]
node_compile_hint: {mode: constraint, create_worknodes: false, create_nodeseeds: false}
source_lineage:
  - "Plans/Decision_Log.md#DL-2615"
  - "/mnt/Cursor/share/puppet-master/2026-12-02-build-practices-handoff/README.md, Part A items A4, A6, A7, A11 and A8"
  - "pm-mail 1202203048 (pm7-build, 2026-12-02): owner split"
preserved_exact_tokens:
  - "PASS"
  - "TestRunReceipts"
  - "joined build"
  - "legal neighbour"
  - "test capability blocker"
  - "blocked"
  - "silencing switch"
  - "published-API paths"
  - "Evidence presence"
negative_constraints:
  - "Do not count a required replay that did not run as passed."
  - "Do not use a builder's own run as the independent replay."
  - "Do not accept a builder's self-approval for a diff-audit exception."
  - "Do not let an unsupported Auditor claim block or start repair."
owner_hints: ["Plans/Progression_Gates.md", "Plans/Executor_Protocol.md", "Plans/Automated_Testing_System.md", "Plans/Models_System.md", "Plans/Settings_System.md"]
```

ContractRef: ContractName:Plans/Decision_Log.md#DL-2615, ContractName:Plans/Progression_Gates.md#PG-017, ContractName:Plans/Progression_Gates.md#PG-018, ContractName:Plans/Progression_Gates.md#PG-021, ContractName:Plans/Progression_Gates.md#PG-022, ContractName:Plans/Progression_Gates.md#PG-023, ContractName:Plans/Progression_Gates.md#PG-028, ContractName:Plans/Progression_Gates.md#PG-031, ContractName:Plans/Progression_Gates.md#PG-033, ContractName:Plans/Progression_Gates.md#GATE-005, ContractName:Plans/Progression_Gates.md#GATE-010, ContractName:Plans/Progression_Gates.md#GATE-011, ContractName:Plans/Plan_To_Node_Compilation.md, ContractName:Plans/Planning_Wizard.md#PWIZ-114, ContractName:Plans/Planning_Wizard.md#PWIZ-117, ContractName:Plans/Planning_Wizard.md#PWIZ-118, ContractName:Plans/Planning_Wizard.md#PWIZ-119, ContractName:Plans/Planning_Wizard.md#PWIZ-121, ContractName:Plans/Planning_Wizard.md#PWIZ-123, ContractName:Plans/Planning_Wizard.md#PWIZ-125, ContractName:Plans/Planning_Wizard.md#PWIZ-126, ContractName:Plans/Automated_Testing_System.md#ATS-004, ContractName:Plans/Automated_Testing_System.md#ATS-005, ContractName:Plans/Automated_Testing_System.md#ATS-027, ContractName:Plans/Automated_Testing_System.md#ATS-401, ContractName:Plans/Automated_Testing_System.md#ATS-402, ContractName:Plans/Executor_Protocol.md#EP-101, ContractName:Plans/Executor_Protocol.md#EP-104, ContractName:Plans/Executor_Protocol.md#EP-106, ContractName:Plans/Models_System.md#MS-200, ContractName:Plans/Settings_System.md#SSYS-078, ContractName:Plans/Executor_Protocol.md#EP-1120, ContractName:Plans/Planning_Wizard.md#PWIZ-124, ContractName:Plans/Planning_Wizard.md#PWIZ-128
